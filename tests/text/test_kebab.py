from fai_core.text.kebab import kebab_name


class HerdrApp:
    pass


class GitHubActions:
    pass


def test_kebab_name_splits_every_capital() -> None:
    assert kebab_name(HerdrApp) == "herdr-app"


def test_kebab_name_keeps_brand_capitals_in_one_word() -> None:
    assert kebab_name(GitHubActions, brand=True) == "github-actions"
    assert kebab_name(GitHubActions) == "git-hub-actions"
