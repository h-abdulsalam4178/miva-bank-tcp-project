from tests_suite import TESTS, build_bank

PAIRS = [("TC003", "F01", "lockout triggers one attempt too late"),
         ("TC009", "F04", "zero-amount transfer is accepted"),
         ("TC012", "F06", "transfer fee ignored in the balance check"),
         ("TC017", "F08", "payment at the limit wrongly refused"),
         ("TC026", "F13", "history shown oldest first")]


def outcome(test_function, faults=()):
    try:
        test_function(build_bank(faults))
        return "PASS"
    except Exception:
        return "FAIL"


lookup = {t[0]: t for t in TESTS}
for test_id, fault, meaning in PAIRS:
    description, function = lookup[test_id][1], lookup[test_id][3]
    print(test_id, description)
    print("   correct bank  :", outcome(function))
    caught = outcome(function, (fault,))
    print("   bug", fault, "on  :", caught, "(" + meaning + ")")
    print()