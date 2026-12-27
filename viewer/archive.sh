#!/usr/bin/env bash
# Run on a GitHub Actions runner after verifying the release attachment.
set -euo pipefail
site="$RUNNER_TEMP/site"
repo="repos/$GITHUB_REPOSITORY"
tag_pattern='v(0|[1-9][0-9]*)(\.(0|[1-9][0-9]*)){2}'
site_pattern="^(\.nojekyll|index\.html|$tag_pattern/index\.html)$"
gh api --paginate "$repo/releases" \
  --jq '.[] | select(.draft == false and .prerelease == false) | select(any(.assets[]; .name == "index.html")) | .tag_name' \
  | grep -E "^$tag_pattern$" | sort -Vu > "$RUNNER_TEMP/releases.txt"

# Recheck historical downloads too, including when rebuilding from main.
while read -r tag; do
  gh release download "$tag" --pattern index.html --dir "$RUNNER_TEMP/$tag"
  git show "refs/tags/$tag:release/index.html" | cmp - "$RUNNER_TEMP/$tag/index.html"
  printf '%s  %s/index.html\n' "$(sha256sum "$RUNNER_TEMP/$tag/index.html" | cut -d' ' -f1)" "$tag"
done < "$RUNNER_TEMP/releases.txt" > "$RUNNER_TEMP/verified.txt"

# Keep historical viewers in main's history without relying on temporary branches.
# A snapshot is eligible only once the corresponding stable release is public.
while read -r gate tag source_commit expected; do
  grep -Fxq "$gate" "$RUNNER_TEMP/releases.txt" || continue
  if grep -Fxq "$tag" "$RUNNER_TEMP/releases.txt"; then continue; fi
  git merge-base --is-ancestor "$source_commit" "refs/tags/$gate"
  mkdir -p "$RUNNER_TEMP/$tag"
  git show "$source_commit:release/index.html" > "$RUNNER_TEMP/$tag/index.html"
  (cd "$RUNNER_TEMP" && printf '%s  %s/index.html\n' "$expected" "$tag" | sha256sum --check -)
  printf '%s  %s/index.html (snapshot %s)\n' "$expected" "$tag" "$source_commit" >> "$RUNNER_TEMP/verified.txt"
  echo "$tag" >> "$RUNNER_TEMP/releases.txt"
done <<'SNAPSHOTS'
v0.3.0 v0.2.0 cbf5f113a0d6c8212c98829b028a2762bd0d7c0c 4da0219c9d7868b35ee7973cb9894d16464f7261337d57fa68c541c5a6116928
v0.3.6 v0.3.2 be8a03fb1bb134346474783f2f19020c6476e59a b3bbfb38a4d76d2a1266675ecd50975fd80a902c618fe29fc3f93e6db02293a7
v0.3.6 v0.3.3 072f0ba7fda6082e2d40360b38dc2d20d8f80b86 eeedcf777c381a502925b3e5c9570b494b4ce4eb30719bf3a27128c69d4cb6fd
v0.3.6 v0.3.4 485c60acf72461bf3d683e6284eafc93ffcd5687 56512f39b3075353a16ec69057063f80d02ca12f9c62d3102b298d029bf5da33
v0.3.6 v0.3.5 27ae4ea9c911f165da61a3b6b9b1e4bb244b6959 b8fe4c1b497aa0ae841b9060b72bdf4d5242db0f1b83e2d966c62167b3832b6f
SNAPSHOTS
node viewer/site.mjs "$site" "$RUNNER_TEMP/releases.txt" "$RUNNER_TEMP"
touch "$site/.nojekyll"
mode=unconfigured
if gh api "$repo/pages" > "$RUNNER_TEMP/pages.json" 2>/dev/null; then
  mode=$(jq -r 'if .build_type == "workflow" then "workflow"
    elif .source.branch == "gh-pages" and .source.path == "/" then "branch"
    else "other" end' "$RUNNER_TEMP/pages.json")
fi
echo "mode=$mode" >> "$GITHUB_OUTPUT"

# The site has its own history, with no parent from the Blender source branch.
parent=()
ref=refs/remotes/origin/gh-pages
if git rev-parse --verify --quiet "$ref" > /dev/null; then
  if git ls-tree -r --name-only "$ref" | grep -Ev "$site_pattern"; then
    echo 'Unexpected files on gh-pages. Refusing to replace them.' >&2
    exit 1
  fi
  parent=(-p "$ref")
fi
export GIT_INDEX_FILE="$RUNNER_TEMP/pages.index"
git read-tree --empty
git --work-tree="$site" add --force --all
tree=$(git write-tree)
if git ls-tree -r --name-only "$tree" | grep -Ev "$site_pattern"; then
  echo 'Unexpected files in Pages output.' >&2
  exit 1
fi
if [[ ${#parent[@]} == 0 || "$tree" != "$(git rev-parse "$ref^{tree}" 2>/dev/null)" ]]; then
  {
    echo "Update viewers from verified GitHub Releases"
    echo
    cat "$RUNNER_TEMP/verified.txt"
    echo
    echo "Pages source: $mode"
    echo "Run: $GITHUB_SERVER_URL/$GITHUB_REPOSITORY/actions/runs/$GITHUB_RUN_ID"
  } > "$RUNNER_TEMP/message.txt"
  commit=$(git -c user.name='github-actions[bot]' \
    -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
    commit-tree "$tree" "${parent[@]}" -F "$RUNNER_TEMP/message.txt")
  git push origin "$commit:refs/heads/gh-pages"
fi

# A push made with GITHUB_TOKEN does not itself trigger a Pages build.
case "$mode" in
  branch) gh api --method POST "$repo/pages/builds" --silent ;;
  workflow) echo 'Verified Pages archive for deployment from main.' ;;
  *) echo '::notice::Select gh-pages / (root) or GitHub Actions under Settings → Pages.' ;;
esac
