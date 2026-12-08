# Verification gaps

1. Verify setup and launcher behavior on native Linux before advertising support.
2. Select any additional linter and external-review policy. The initial owner uses shell syntax checks and standard-library Python tests.
3. Verify the refreshed shared toolchain in adopting consumers before retiring their previous toolchain recipes or working roots; this root release verifies evaluation, not rebuilt native outputs.
