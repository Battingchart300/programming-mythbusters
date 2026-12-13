def measure(emit, variant):
    for size in (10_000, 100_000, 1_000_000):
        parts = ["0123456789abcdefghij"] * (size // 20)

        def plus():
            text = ""
            for part in parts:
                text = text + part
            return text

        def join():
            return "".join(parts)

        assert plus() == join()
        emit(f"python/{size}/concat/plus", plus)
        emit(f"python/{size}/concat/join", join)
