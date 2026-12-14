from fai_core.text.kebab import kebab_name


class FooBar:
    pass


class OpenAiTools:
    pass


def test_kebab_name_splits_every_capital() -> None:
    assert kebab_name(FooBar) == "foo-bar"


def test_kebab_name_keeps_brand_capitals_in_one_word() -> None:
    assert kebab_name(OpenAiTools, brand=True) == "openai-tools"
    assert kebab_name(OpenAiTools) == "open-ai-tools"
