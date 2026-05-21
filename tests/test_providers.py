from groundwork.providers import ModelProvider, ProviderResult, TokenUsage


def test_provider_implementation_round_trips_output_and_usage():
    class Echo(ModelProvider[str]):
        def invoke(self, *, prompt, image=None):
            return ProviderResult(output=prompt.upper(), usage=TokenUsage(1, 2))

    result = Echo().invoke(prompt="hi")
    assert result.output == "HI"
    assert result.usage.input_tokens == 1
    assert result.usage.output_tokens == 2


def test_default_usage_is_zero():
    assert ProviderResult(output="x").usage == TokenUsage(0, 0)
