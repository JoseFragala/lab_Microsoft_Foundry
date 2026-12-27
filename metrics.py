import time
from dataclasses import dataclass, field


@dataclass
class TurnMetrics:
    start: float = field(default_factory=time.perf_counter)
    first_text: float | None = None
    first_tool: float | None = None
    model_seconds: float = 0.0
    tool_seconds: float = 0.0
    requests: int = 0
    tools: int = 0
    input_tokens: int = 0
    cached_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    complete: bool = True

    def mark_tool(self):
        if self.first_tool is None:
            self.first_tool = time.perf_counter() - self.start

    def record(self, usage, seconds):
        self.requests += 1
        self.model_seconds += seconds
        if usage is None:
            self.complete = False
            return
        self.input_tokens += usage.input_tokens
        self.output_tokens += usage.output_tokens
        if usage.input_tokens_details:
            self.cached_tokens += usage.input_tokens_details.cached_tokens or 0
        if usage.output_tokens_details:
            self.reasoning_tokens += usage.output_tokens_details.reasoning_tokens or 0

    def estimated_cost(self, input_rate=1.25, cached_rate=0.125, output_rate=10.00):
        """Rates are in USD per million tokens."""
        uncached = self.input_tokens - self.cached_tokens
        return (uncached * input_rate + self.cached_tokens * cached_rate
                + self.output_tokens * output_rate) / 1_000_000

    def report(self):
        print(f"Total latency: {time.perf_counter() - self.start:.4f}s")
        print(f"Model requests: {self.requests} ({self.model_seconds:.4f}s)")
        print(f"Tool calls: {self.tools} ({self.tool_seconds:.4f}s)")
        if self.first_text is not None:
            print(f"TTFT: {self.first_text:.2f}s")
        if self.first_tool is not None:
            print(f"TTFC: {self.first_tool:.2f}s")
        if not self.complete:
            print("Token usage incomplete. Cost estimate unavailable.")
            return
        print(f"Input tokens: {self.input_tokens}")
        print(f"Cached tokens: {self.cached_tokens}")
        print(f"Output tokens: {self.output_tokens}")
        print(f"Reasoning tokens: {self.reasoning_tokens}")
        print(f"Non-reasoning output tokens: {self.output_tokens - self.reasoning_tokens}")
        print(f"Total tokens: {self.input_tokens + self.output_tokens}")
        print(f"Estimated cost: US$ {self.estimated_cost():.6f}")
