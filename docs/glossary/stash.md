# Stash

A Git feature (`git stash`) that temporarily saves your unfinished, uncommitted changes off to the side and returns your working folder to a clean state. It is useful when you need to switch branches or pull updates before your current work is ready to commit.


# Stash

Think of `git stash` like putting your messy, half-finished work into a temporary drawer so your desk is clean again. When you are in the middle of editing files and suddenly need to switch branches or pull updates without making a messy commit, stashing hides those changes safely out of the way. Later, once you are back on your branch, you can run `git stash pop` to bring everything right back where you left off.

## Source

Learned from the [official Git documentation for git-stash](https://git-scm.com/docs/git-stash).


## Example

```bash
# Save unfinished changes temporarily
git stash

# Switch branches, do other work, then come back and restore them
git stash pop

