from fai_core.text.kebab import kebab_name


class FooBar:
    pass


def test_kebab_name_splits_every_capital() -> None:
    assert kebab_name(FooBar) == "foo-bar"
