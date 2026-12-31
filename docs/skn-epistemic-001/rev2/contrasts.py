"""The seven questions of Revision 2, the two measures and the verdict rule (PLAN section 7)."""
MARGIN, FAMILY = 0.005, 0.01
QUESTIONS = {                       # name: (environment, arm, minus arm)
    "Q1": ("BOTH", "HA", "B"), "Q2": ("FAULTY", "HV", "HA"), "Q3": ("FAULTY", "RV", "HV"), "Q4": ("CHANGING", "RV", "HV"),
    "Q5": ("FAULTY", "HC", "HV"), "Q6": ("FAULTY", "HC", "HT"), "Q7": ("CHANGING", "HC", "HV")}
MEASURES = ("FIRST", "TEAM")
ALPHA = FAMILY / (len(QUESTIONS) * len(MEASURES))


def verdict(bounds):
    if bounds is None: return "NO INTERVAL"
    low, high = bounds
    if low > MARGIN: return "BETTER"
    if high < -MARGIN: return "WORSE"
    if -MARGIN < low and high < MARGIN: return "NO RELEVANT DIFFERENCE"
    return "UNDECIDED"
