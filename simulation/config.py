"""All fixed settings of the experiment. Change values here only, never inside other files."""

# Random seeds. Each part of the pipeline has its own seed so that changing
# one part (for example the bootstrap) does not change the benchmark.
SEED_BENCHMARK = 2027   # boards and commands
SEED_USER = 17          # simulated user's answers
SEED_BOOTSTRAP = 24     # bootstrap resampling

# Benchmark size (Section V).
N_BOARDS = 30
MIN_CARDS, MAX_CARDS = 20, 60
N_DEV_BOARDS = 8        # 8 boards hold the 50 dev commands, 22 boards hold the 150 test commands
N_DEV_COMMANDS = 50
N_TEST_COMMANDS = 150

# Board vocabulary. Titles are "<verb> <object> <noun>", so many cards share words
# and short references are ambiguous.
COLUMNS = ["backlog", "to do", "in progress", "review", "done"]
PEOPLE = ["aidar", "dana", "erlan", "madina", "nurlan", "aruzhan", "timur", "zhanna"]
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "next week"]
TITLE_VERBS = ["fix", "update", "add", "refactor", "test", "design", "write", "check"]
TITLE_OBJECTS = ["login", "signup", "payment", "search", "profile", "dashboard",
                 "notification", "report", "export", "upload", "settings", "calendar"]
TITLE_NOUNS = ["bug", "page", "api", "form", "tests", "docs", "timeout", "validation",
               "layout", "endpoint"]

# Actions and their reversibility (Section V).
ACTIONS = {
    "move": "reversible",
    "assign": "reversible",
    "edit_due": "reversible",
    "archive": "irreversible",
    "delete": "irreversible",
}

# Command generation.
P_GOLD_FROM_RECENT = 0.5   # half of the commands refer to one of the 10 most recently touched cards
N_RECENT = 10
P_COLUMN_QUALIFIER = 0.25  # "the login bug in review"
P_PERSON_QUALIFIER = 0.25  # "dana's login bug"
P_TYPO = 0.3               # one typo in one reference word

# Matcher weights (fixed before any run; not tuned on any split).
W_TOKEN = 2.0       # per reference word found in the title
W_COLUMN = 1.5      # card is in the column named in the reference
W_PERSON = 1.5      # card is assigned to the person named in the reference
W_RECENCY = 1.0     # 1 for the most recently touched card, 0 for the least
SOFTMAX_TEMPERATURE = 1.0

# Cost model defaults and sensitivity grid (Section V).
DEFAULTS = {"w_rev": 1.0, "w_irr": 10.0, "c_q": 1.5, "alpha": 0.2}
USER_ERROR_RATES = [0.0, 0.05, 0.10]
GRID_W_IRR = [3.0, 10.0, 30.0]
GRID_C_Q = [0.5, 1.5, 3.0]
GRID_ALPHA = [0.0, 0.2, 0.5]

# Threshold policy: tau is chosen on the dev split from this grid.
TAU_GRID = [round(0.01 * i, 2) for i in range(101)]

# Bootstrap.
N_BOOTSTRAP_MAIN = 10000
N_BOOTSTRAP_GRID = 2000

# Trade-off figure: e used for the figure, and the c_q values swept for the proposed policy.
FIGURE_E = 0.05
FIGURE_CQ_SWEEP = [0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 10.0]
