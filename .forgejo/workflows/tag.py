# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "dunamai>=1.26.1",
#     "gitpython>=3.1.49",
#     "git-cliff>=2.13.1",
# ]
# ///

# this script is intended to manage tags in the main branch
# new minor/major? tag it & push, additionally create a new branch for the older patch release and push

from git import Repo
from dunamai import Version, Pattern
import subprocess

repo = Repo()

# get the previous tag, if there is no tag, exit
previous_tag = Version.from_git(pattern=Pattern.DefaultUnprefixed).base

# let git cliff compute the new tag based on the commit messages and create a new tag with the computed tag
new_tag_result = subprocess.run(["git-cliff", "--bumped-version", "--offline"], capture_output=True, text=True)
new_tag = new_tag_result.stdout.strip()

if not new_tag:
    print("Could not compute new tag, exiting.")
    print(new_tag_result.stderr)
    exit(1)

if new_tag == previous_tag:
    print("No new tag computed, exiting.")
    exit(0)

new_tag_dunamai = Version.parse(new_tag, pattern=Pattern.DefaultUnprefixed).base
new_tag_parts = new_tag_dunamai.split(".")
previous_tag_parts = previous_tag.split(".")

origin = repo.remote(name="origin")

# check if this is the main branch, if not exit
if repo.active_branch.name != "main":
    print("Not on main branch, exiting.")
    exit(1)

repo.create_tag(new_tag)

# push new tag
origin.push(new_tag)

print(new_tag+" created and pushed")

# from here, the usual workflows (publish.yaml) take over