MIN_TESTS = 2        # minimum tests completed before the popup can display
MIN_TURNS = 6        # cumulative turns a group needs
CONSISTENCY = 0.6    # share of tests where the group must be worse
MAX_FINDINGS = 3

# How much worse than the other turns a group must be to be flagged?
THRESHOLD = {
    "errors": 0.25,  # error rate at least 25 percent higher
    "slow": 0.50,    # average response time at least 50% longer
}


def _error_rate(rs):
    return sum(not r.is_correct for r in rs) / len(rs)


def _avg_time(rs):
    return sum(r.response_time_ms for r in rs) / len(rs)


def _score(metric, group, rest):
    if metric == "errors":
        return _error_rate(group) - _error_rate(rest)
    return _avg_time(group) / max(_avg_time(rest), 1) - 1


def _split(rs, label_of, label):
    group = [r for r in rs if label_of(r) == label]
    rest = [r for r in rs if label_of(r) != label]
    return group, rest


def _repeats_across_tests(metric, label_of, label, tests):
    seen = worse = 0
    for rs in tests.values():
        group, rest = _split(rs, label_of, label)
        if group and rest:
            seen += 1
            worse += _score(metric, group, rest) > 0
    return seen >= MIN_TESTS and worse / seen >= CONSISTENCY


def find_cumulative_outliers(responses, dimensions):
    tests = {}
    for r in responses:
        tests.setdefault(r.test_id, []).append(r)
    if len(tests) < MIN_TESTS:
        return []

    findings = []
    for title, label_of in dimensions.items():
        for label in {label_of(r) for r in responses}:
            group, rest = _split(responses, label_of, label)
            if len(group) < MIN_TURNS or not rest:
                continue

            for metric, threshold in THRESHOLD.items():
                score = _score(metric, group, rest)
                if score < threshold:
                    continue
                if not _repeats_across_tests(metric, label_of, label, tests):
                    continue

                if metric == "errors":
                    text = (
                        f"{title}: {label}: {round(_error_rate(group) * 100)}% "
                        f"incorrect, compared with "
                        f"{round(_error_rate(rest) * 100)}% on other turns."
                    )
                else:
                    text = (
                        f"{title}: {label}: average response time "
                        f"{round(_avg_time(group))} ms, compared with "
                        f"{round(_avg_time(rest))} ms on other turns."
                    )
                # Rank by how far past its threshold each finding is
                findings.append((score / threshold, text))

    findings.sort(reverse=True)
    return [{"description": text} for _, text in findings[:MAX_FINDINGS]]