import os
import customtkinter as ctk
import cv2
from PIL import Image
import time
from src.utils import init_mediapipe_hands, extract_landmarks, draw_landmarks
from src.predict import GesturePredictor
from src.speech import SpeechEngine

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Vibrant Studio Color Palette
BG_APP = "#0B0F19"
BG_CARD = "#131A2A"
BG_INNER = "#1B2438"
BORDER_SUBTLE = "#2A3650"
ACCENT_BLUE = "#0EA5E9"        # Vibrant Sky Blue
ACCENT_BLUE_HOVER = "#0284C7"
ACCENT_INDIGO = "#6366F1"      # Vibrant Indigo
ACCENT_GREEN = "#10B981"       # Emerald Green
ACCENT_GREEN_HOVER = "#059669"
ACCENT_RED = "#F43F5E"         # Vibrant Rose Red
ACCENT_RED_HOVER = "#E11D48"
ACCENT_AMBER = "#F59E0B"       # Warm Amber
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

COMMON_WORDS = [
    "HELLO", "HI", "HEY", "BYE", "GOODBYE", "WELCOME", "PLEASE", "THANK", "THANKS", "SORRY", "EXCUSE", "YES",
    "NO", "OKAY", "SURE", "MORNING", "AFTERNOON", "EVENING", "NIGHT", "I", "ME", "MY", "MINE", "YOU",
    "YOUR", "WE", "US", "OUR", "THEY", "THEM", "HE", "HIM", "SHE", "HER", "THIS", "THAT",
    "WHO", "WHAT", "WHERE", "WHEN", "WHY", "HOW", "FRIEND", "FAMILY", "MOTHER", "FATHER", "BROTHER", "SISTER",
    "TEACHER", "STUDENT", "DOCTOR", "SIR", "MAAM", "AM", "IS", "ARE", "WAS", "WERE", "BE", "BEEN",
    "HAVE", "HAS", "HAD", "DO", "DOES", "DID", "CAN", "COULD", "WILL", "WOULD", "SHOULD", "GO",
    "GOING", "COME", "COMING", "WAIT", "STOP", "START", "HELP", "NEED", "WANT", "LIKE", "LOVE", "KNOW",
    "THINK", "UNDERSTAND", "SPEAK", "SIGN", "LISTEN", "LOOK", "SEE", "CALL", "TEXT", "READ", "WRITE", "LEARN",
    "STUDY", "WORK", "EAT", "DRINK", "SLEEP", "OPEN", "CLOSE", "GIVE", "TAKE", "MAKE", "SHOW", "TELL",
    "ASK", "GOOD", "GREAT", "FINE", "NICE", "HAPPY", "SAD", "TIRED", "HUNGRY", "THIRSTY", "SICK", "PAIN",
    "COLD", "HOT", "FAST", "SLOW", "EASY", "HARD", "NEW", "OLD", "BIG", "SMALL", "RIGHT", "WRONG",
    "READY", "BUSY", "FREE", "IMPORTANT", "URGENT", "WATER", "FOOD", "COFFEE", "TEA", "MILK", "MEDICINE", "HOSPITAL",
    "EMERGENCY", "HOME", "HOUSE", "ROOM", "SCHOOL", "COLLEGE", "UNIVERSITY", "CLASS", "OFFICE", "BANK", "SHOP", "PHONE",
    "LAPTOP", "CAMERA", "BOOK", "PEN", "MONEY", "CAR", "BUS", "TRAIN", "TIME", "TODAY", "TOMORROW", "YESTERDAY",
    "NOW", "LATER", "SOON", "ALWAYS", "NEVER", "NAME", "DAV", "JALANDHAR", "MOHALI", "APPTECHIES", "PROJECT", "GESTURE",
    "LANGUAGE", "AI", "PYTHON", "COMPUTER", "SCIENCE", "ENGINEERING", "DEMO", "LIVE", "VOICE", "AND", "OR", "BUT",
    "BECAUSE", "WITH", "FOR", "FROM", "TO", "IN", "ON", "AT", "THE", "A", "AN", "VERY",
    "MUCH", "MORE", "ALL", "SOME", "ONE", "TWO", "THREE", "FOUR", "FIVE", "OF", "BY", "IT",
    "NOT", "AS", "ABOUT", "IF", "PAGE", "SEARCH", "OTHER", "INFORMATION", "SITE", "UP", "MAY", "WHICH",
    "THEIR", "NEWS", "OUT", "USE", "ANY", "THERE", "ONLY", "SO", "HIS", "CONTACT", "HERE", "BUSINESS",
    "WEB", "ALSO", "GET", "PM", "VIEW", "ONLINE", "FIRST", "SERVICES", "THESE", "CLICK", "ITS", "SERVICE",
    "THAN", "FIND", "PRICE", "DATE", "BACK", "TOP", "PEOPLE", "LIST", "JUST", "OVER", "STATE", "YEAR",
    "DAY", "INTO", "EMAIL", "HEALTH", "WORLD", "RE", "NEXT", "USED", "LAST", "MOST", "PRODUCTS", "MUSIC",
    "BUY", "DATA", "PRODUCT", "SYSTEM", "POST", "CITY", "ADD", "POLICY", "NUMBER", "SUCH", "AVAILABLE", "COPYRIGHT",
    "SUPPORT", "MESSAGE", "AFTER", "BEST", "SOFTWARE", "THEN", "JAN", "VIDEO", "WELL", "INFO", "RIGHTS", "PUBLIC",
    "BOOKS", "HIGH", "THROUGH", "EACH", "LINKS", "REVIEW", "YEARS", "ORDER", "PRIVACY", "ITEMS", "COMPANY", "GROUP",
    "MANY", "USER", "SAID", "DE", "SET", "UNDER", "GENERAL", "RESEARCH", "JANUARY", "MAIL", "FULL", "MAP",
    "REVIEWS", "PROGRAM", "LIFE", "GAMES", "WAY", "DAYS", "MANAGEMENT", "PART", "UNITED", "HOTEL", "REAL", "ITEM",
    "INTERNATIONAL", "CENTER", "EBAY", "MUST", "STORE", "TRAVEL", "COMMENTS", "MADE", "DEVELOPMENT", "REPORT", "OFF", "MEMBER",
    "DETAILS", "LINE", "TERMS", "BEFORE", "HOTELS", "SEND", "TYPE", "LOCAL", "THOSE", "USING", "RESULTS", "EDUCATION",
    "NATIONAL", "DESIGN", "POSTED", "INTERNET", "ADDRESS", "COMMUNITY", "WITHIN", "STATES", "AREA", "DVD", "SHIPPING", "RESERVED",
    "SUBJECT", "BETWEEN", "FORUM", "LONG", "BASED", "CODE", "EVEN", "BLACK", "CHECK", "SPECIAL", "PRICES", "WEBSITE",
    "INDEX", "BEING", "WOMEN", "FILE", "LINK", "TECHNOLOGY", "SOUTH", "CASE", "SAME", "PAGES", "UK", "VERSION",
    "SECTION", "OWN", "FOUND", "SPORTS", "RELATED", "SECURITY", "BOTH", "COUNTY", "AMERICAN", "PHOTO", "GAME", "MEMBERS",
    "POWER", "WHILE", "CARE", "NETWORK", "DOWN", "SYSTEMS", "TOTAL", "PLACE", "END", "FOLLOWING", "DOWNLOAD", "WITHOUT",
    "PER", "ACCESS", "NORTH", "RESOURCES", "CURRENT", "POSTS", "MEDIA", "LAW", "CONTROL", "HISTORY", "PICTURES", "SIZE",
    "ART", "PERSONAL", "SINCE", "INCLUDING", "GUIDE", "DIRECTORY", "BOARD", "LOCATION", "CHANGE", "WHITE", "RATING", "RATE",
    "GOVERNMENT", "CHILDREN", "DURING", "USA", "RETURN", "STUDENTS", "SHOPPING", "ACCOUNT", "TIMES", "SITES", "LEVEL", "DIGITAL",
    "PROFILE", "PREVIOUS", "FORM", "EVENTS", "JOHN", "MAIN", "HOURS", "IMAGE", "DEPARTMENT", "TITLE", "DESCRIPTION", "NON",
    "INSURANCE", "ANOTHER", "SHALL", "PROPERTY", "CD", "STILL", "QUALITY", "EVERY", "LISTING", "CONTENT", "COUNTRY", "PRIVATE",
    "LITTLE", "VISIT", "SAVE", "TOOLS", "LOW", "REPLY", "CUSTOMER", "DECEMBER", "COMPARE", "MOVIES", "INCLUDE", "VALUE",
    "ARTICLE", "YORK", "MAN", "CARD", "JOBS", "PROVIDE", "SOURCE", "AUTHOR", "DIFFERENT", "PRESS", "SALE", "AROUND",
    "PRINT", "COURSE", "JOB", "CANADA", "PROCESS", "TEEN", "STOCK", "TRAINING", "TOO", "CREDIT", "POINT", "JOIN",
    "MEN", "CATEGORIES", "ADVANCED", "WEST", "SALES", "ENGLISH", "LEFT", "TEAM", "ESTATE", "BOX", "CONDITIONS", "SELECT",
    "WINDOWS", "PHOTOS", "GAY", "THREAD", "WEEK", "CATEGORY", "NOTE", "LARGE", "GALLERY", "TABLE", "REGISTER", "HOWEVER",
    "JUNE", "OCTOBER", "NOVEMBER", "MARKET", "LIBRARY", "REALLY", "ACTION", "SERIES", "MODEL", "FEATURES", "AIR", "INDUSTRY",
    "PLAN", "HUMAN", "PROVIDED", "TV", "REQUIRED", "SECOND", "ACCESSORIES", "COST", "MOVIE", "FORUMS", "MARCH", "LA",
    "SEPTEMBER", "BETTER", "SAY", "QUESTIONS", "JULY", "YAHOO", "MEDICAL", "TEST", "DEC", "SERVER", "PC", "APPLICATION",
    "CART", "STAFF", "ARTICLES", "SAN", "FEEDBACK", "AGAIN", "PLAY", "LOOKING", "ISSUES", "APRIL", "USERS", "COMPLETE",
    "STREET", "TOPIC", "COMMENT", "FINANCIAL", "THINGS", "WORKING", "AGAINST", "STANDARD", "TAX", "PERSON", "BELOW", "MOBILE",
    "LESS", "GOT", "BLOG", "PARTY", "PAYMENT", "EQUIPMENT", "LOGIN", "LET", "PROGRAMS", "OFFERS", "LEGAL", "ABOVE",
    "RECENT", "PARK", "STORES", "SIDE", "ACT", "PROBLEM", "RED", "MEMORY", "PERFORMANCE", "SOCIAL", "AUGUST", "QUOTE",
    "STORY", "SELL", "OPTIONS", "EXPERIENCE", "RATES", "CREATE", "KEY", "BODY", "YOUNG", "AMERICA", "FIELD", "FEW",
    "EAST", "PAPER", "SINGLE", "II", "AGE", "ACTIVITIES", "CLUB", "EXAMPLE", "GIRLS", "ADDITIONAL", "PASSWORD", "LATEST",
    "SOMETHING", "ROAD", "GIFT", "QUESTION", "CHANGES", "CA", "TEXAS", "OCT", "PAY", "POKER", "STATUS", "BROWSE",
    "ISSUE", "RANGE", "BUILDING", "SELLER", "COURT", "FEBRUARY", "RESULT", "AUDIO", "LIGHT", "WAR", "NOV", "OFFER",
    "BLUE", "GROUPS", "AL", "GIVEN", "FILES", "EVENT", "RELEASE", "ANALYSIS", "REQUEST", "FAX", "CHINA", "MAKING",
    "PICTURE", "NEEDS", "POSSIBLE", "MIGHT", "PROFESSIONAL", "YET", "MONTH", "MAJOR", "STAR", "AREAS", "FUTURE", "SPACE",
    "COMMITTEE", "HAND", "SUN", "CARDS", "PROBLEMS", "LONDON", "WASHINGTON", "MEETING", "RSS", "BECOME", "INTEREST", "ID",
    "CHILD", "KEEP", "ENTER", "CALIFORNIA", "SHARE", "SIMILAR", "GARDEN", "SCHOOLS", "MILLION", "ADDED", "REFERENCE", "COMPANIES",
    "LISTED", "BABY", "LEARNING", "ENERGY", "RUN", "DELIVERY", "NET", "POPULAR", "TERM", "FILM", "STORIES", "PUT",
    "COMPUTERS", "JOURNAL", "REPORTS", "CO", "TRY", "CENTRAL", "IMAGES", "PRESIDENT", "NOTICE", "ORIGINAL", "HEAD", "RADIO",
    "UNTIL", "CELL", "COLOR", "SELF", "COUNCIL", "AWAY", "INCLUDES", "TRACK", "AUSTRALIA", "DISCUSSION", "ARCHIVE", "ONCE",
    "OTHERS", "ENTERTAINMENT", "AGREEMENT", "FORMAT", "LEAST", "SOCIETY", "MONTHS", "LOG", "SAFETY", "FRIENDS", "FAQ", "TRADE",
    "EDITION", "CARS", "MESSAGES", "MARKETING", "FURTHER", "UPDATED", "ASSOCIATION", "ABLE", "HAVING", "PROVIDES", "DAVID", "FUN",
    "ALREADY", "GREEN", "STUDIES", "COMMON", "DRIVE", "SPECIFIC", "SEVERAL", "GOLD", "FEB", "LIVING", "SEP", "COLLECTION",
    "CALLED", "SHORT", "ARTS", "LOT", "DISPLAY", "LIMITED", "POWERED", "SOLUTIONS", "MEANS", "DIRECTOR", "DAILY", "BEACH",
    "PAST", "NATURAL", "WHETHER", "DUE", "ET", "ELECTRONICS", "UPON", "PERIOD", "PLANNING", "DATABASE", "SAYS", "OFFICIAL",
    "WEATHER", "MAR", "LAND", "AVERAGE", "DONE", "TECHNICAL", "WINDOW", "FRANCE", "PRO", "REGION", "ISLAND", "RECORD",
    "DIRECT", "MICROSOFT", "CONFERENCE", "ENVIRONMENT", "RECORDS", "ST", "DISTRICT", "CALENDAR", "COSTS", "STYLE", "URL", "FRONT",
    "STATEMENT", "UPDATE", "PARTS", "AUG", "EVER", "DOWNLOADS", "EARLY", "MILES", "SOUND", "RESOURCE", "PRESENT", "APPLICATIONS",
    "EITHER", "AGO", "DOCUMENT", "WORD", "WORKS", "MATERIAL", "BILL", "APR", "WRITTEN", "TALK", "FEDERAL", "HOSTING",
    "RULES", "FINAL", "ADULT", "TICKETS", "THING", "CENTRE", "REQUIREMENTS", "VIA", "CHEAP", "KIDS", "FINANCE", "TRUE",
    "MINUTES", "ELSE", "MARK", "THIRD", "ROCK", "GIFTS", "EUROPE", "READING", "TOPICS", "BAD", "INDIVIDUAL", "TIPS",
    "PLUS", "AUTO", "COVER", "USUALLY", "EDIT", "TOGETHER", "VIDEOS", "PERCENT", "FUNCTION", "FACT", "UNIT", "GETTING",
    "GLOBAL", "TECH", "MEET", "FAR", "ECONOMIC", "EN", "PLAYER", "PROJECTS", "LYRICS", "OFTEN", "SUBSCRIBE", "SUBMIT",
    "GERMANY", "AMOUNT", "WATCH", "INCLUDED", "FEEL", "THOUGH", "RISK", "EVERYTHING", "DEALS", "VARIOUS", "WORDS", "LINUX",
    "JUL", "PRODUCTION", "COMMERCIAL", "JAMES", "WEIGHT", "TOWN", "HEART", "ADVERTISING", "RECEIVED", "CHOOSE", "TREATMENT", "NEWSLETTER",
    "ARCHIVES", "POINTS", "KNOWLEDGE", "MAGAZINE", "ERROR", "JUN", "GIRL", "CURRENTLY", "CONSTRUCTION", "TOYS", "REGISTERED", "CLEAR",
    "GOLF", "RECEIVE", "DOMAIN", "METHODS", "CHAPTER", "MAKES", "PROTECTION", "POLICIES", "LOAN", "WIDE", "BEAUTY", "MANAGER",
    "INDIA", "POSITION", "TAKEN", "SORT", "LISTINGS", "MODELS", "MICHAEL", "KNOWN", "HALF", "CASES", "STEP", "FLORIDA",
    "SIMPLE", "QUICK", "NONE", "WIRELESS", "LICENSE", "PAUL", "FRIDAY", "LAKE", "WHOLE", "ANNUAL", "PUBLISHED", "BASIC",
    "SONY", "SHOWS", "CORPORATE", "GOOGLE", "CHURCH", "METHOD", "PURCHASE", "CUSTOMERS", "ACTIVE", "RESPONSE", "PRACTICE", "HARDWARE",
    "FIGURE", "MATERIALS", "FIRE", "HOLIDAY", "CHAT", "ENOUGH", "DESIGNED", "ALONG", "AMONG", "DEATH", "WRITING", "SPEED",
    "HTML", "COUNTRIES", "LOSS", "FACE", "BRAND", "DISCOUNT", "HIGHER", "EFFECTS", "CREATED", "REMEMBER", "STANDARDS", "OIL",
    "BIT", "YELLOW", "POLITICAL", "INCREASE", "ADVERTISE", "KINGDOM", "BASE", "NEAR", "ENVIRONMENTAL", "THOUGHT", "STUFF", "FRENCH",
    "STORAGE", "OH", "JAPAN", "DOING", "LOANS", "SHOES", "ENTRY", "STAY", "NATURE", "ORDERS", "AVAILABILITY", "AFRICA",
    "SUMMARY", "TURN", "MEAN", "GROWTH", "NOTES", "AGENCY", "KING", "MONDAY", "EUROPEAN", "ACTIVITY", "COPY", "ALTHOUGH",
    "DRUG", "PICS", "WESTERN", "INCOME", "FORCE", "CASH", "EMPLOYMENT", "OVERALL", "BAY", "RIVER", "COMMISSION", "AD",
    "PACKAGE", "CONTENTS", "SEEN", "PLAYERS", "ENGINE", "PORT", "ALBUM", "REGIONAL", "SUPPLIES", "STARTED", "ADMINISTRATION", "BAR",
    "INSTITUTE", "VIEWS", "PLANS", "DOUBLE", "DOG", "BUILD", "SCREEN", "EXCHANGE", "TYPES", "SPONSORED", "LINES", "ELECTRONIC",
    "CONTINUE", "ACROSS", "BENEFITS", "NEEDED", "SEASON", "APPLY", "SOMEONE", "HELD", "NY", "ANYTHING", "PRINTER", "CONDITION",
    "EFFECTIVE", "BELIEVE", "ORGANIZATION", "EFFECT", "ASKED", "EUR", "MIND", "SUNDAY", "SELECTION", "CASINO", "PDF", "LOST",
    "TOUR", "MENU", "VOLUME", "CROSS", "ANYONE", "MORTGAGE", "HOPE", "SILVER", "CORPORATION", "WISH", "INSIDE", "SOLUTION",
    "MATURE", "ROLE", "RATHER", "WEEKS", "ADDITION", "CAME", "SUPPLY", "NOTHING", "CERTAIN", "USR", "EXECUTIVE", "RUNNING",
    "LOWER", "NECESSARY", "UNION", "JEWELRY", "ACCORDING", "DC", "CLOTHING", "MON", "COM", "PARTICULAR", "NAMES", "ROBERT",
    "HOMEPAGE", "HOUR", "GAS", "SKILLS", "SIX", "BUSH", "ISLANDS", "ADVICE", "CAREER", "MILITARY", "RENTAL", "DECISION",
    "LEAVE", "BRITISH", "TEENS", "PRE", "HUGE", "SAT", "WOMAN", "FACILITIES", "ZIP", "BID", "KIND", "SELLERS",
    "MIDDLE", "MOVE", "CABLE", "OPPORTUNITIES", "TAKING", "VALUES", "DIVISION", "TUESDAY", "OBJECT", "LESBIAN", "APPROPRIATE", "MACHINE",
    "LOGO", "LENGTH", "ACTUALLY", "SCORE", "STATISTICS", "CLIENT", "OK", "RETURNS", "CAPITAL", "FOLLOW", "SAMPLE", "INVESTMENT",
    "SENT", "SHOWN", "SATURDAY", "CHRISTMAS", "ENGLAND", "CULTURE", "BAND", "FLASH", "MS", "LEAD", "GEORGE", "CHOICE",
    "WENT", "STARTING", "REGISTRATION", "FRI", "THURSDAY", "COURSES", "CONSUMER", "AIRPORT", "FOREIGN", "ARTIST", "OUTSIDE", "FURNITURE",
    "LEVELS", "CHANNEL", "LETTER", "MODE", "PHONES", "IDEAS", "WEDNESDAY", "STRUCTURE", "FUND", "SUMMER", "ALLOW", "DEGREE",
    "CONTRACT", "BUTTON", "RELEASES", "WED", "HOMES", "SUPER", "MALE", "MATTER", "CUSTOM", "VIRGINIA", "ALMOST", "TOOK",
    "LOCATED", "MULTIPLE", "ASIAN", "DISTRIBUTION", "EDITOR", "INN", "INDUSTRIAL", "CAUSE", "POTENTIAL", "SONG", "CNET", "LTD",
    "LOS", "HP", "FOCUS", "LATE", "FALL", "FEATURED", "IDEA", "ROOMS", "FEMALE", "RESPONSIBLE", "INC", "COMMUNICATIONS",
    "WIN", "ASSOCIATED", "THOMAS", "PRIMARY", "CANCER", "NUMBERS", "REASON", "TOOL", "BROWSER", "SPRING", "FOUNDATION", "ANSWER",
    "EG", "FRIENDLY", "SCHEDULE", "DOCUMENTS", "COMMUNICATION", "PURPOSE", "FEATURE", "BED", "COMES", "POLICE", "EVERYONE", "INDEPENDENT",
    "IP", "APPROACH", "CAMERAS", "BROWN", "PHYSICAL", "OPERATING", "HILL", "MAPS", "DEAL", "HOLD", "RATINGS", "CHICAGO",
    "FORMS", "GLASS", "TUE", "SMITH", "WANTED", "DEVELOPED", "SAFE", "UNIQUE", "SURVEY", "PRIOR", "TELEPHONE", "SPORT",
    "FEED", "ANIMAL", "SOURCES", "MEXICO", "POPULATION", "PA", "REGULAR", "SECURE", "NAVIGATION", "OPERATIONS", "THEREFORE", "SIMPLY",
    "EVIDENCE", "STATION", "CHRISTIAN", "ROUND", "PAYPAL", "FAVORITE", "OPTION", "MASTER", "VALLEY", "RECENTLY", "PROBABLY", "THU",
    "RENTALS", "SEA", "BUILT", "PUBLICATIONS", "BLOOD", "CUT", "WORLDWIDE", "IMPROVE", "CONNECTION", "PUBLISHER", "HALL", "LARGER",
    "ANTI", "NETWORKS", "EARTH", "PARENTS", "NOKIA", "IMPACT", "TRANSFER", "INTRODUCTION", "KITCHEN", "STRONG", "TEL", "CAROLINA",
    "WEDDING", "PROPERTIES", "GROUND", "OVERVIEW", "SHIP", "ACCOMMODATION", "OWNERS", "DISEASE", "TX", "EXCELLENT", "PAID", "ITALY",
    "PERFECT", "HAIR", "OPPORTUNITY", "KIT", "CLASSIC", "BASIS", "COMMAND", "CITIES", "WILLIAM", "EXPRESS", "AWARD", "DISTANCE",
    "TREE", "PETER", "ASSESSMENT", "ENSURE", "THUS", "WALL", "IE", "INVOLVED", "EL", "EXTRA", "ESPECIALLY", "INTERFACE",
    "PARTNERS", "BUDGET", "RATED", "GUIDES", "SUCCESS", "MAXIMUM", "MA", "OPERATION", "EXISTING", "QUITE", "SELECTED", "BOY",
    "AMAZON", "PATIENTS", "RESTAURANTS", "BEAUTIFUL", "WARNING", "WINE", "LOCATIONS", "HORSE", "VOTE", "FORWARD", "FLOWERS", "STARS",
    "SIGNIFICANT", "LISTS", "TECHNOLOGIES", "OWNER", "RETAIL", "ANIMALS", "USEFUL", "DIRECTLY", "MANUFACTURER", "WAYS", "EST", "SON",
    "PROVIDING", "RULE", "MAC", "HOUSING", "TAKES", "III", "GMT", "BRING", "CATALOG", "SEARCHES", "MAX", "TRYING",
    "AUTHORITY", "CONSIDERED", "TOLD", "XML", "TRAFFIC", "PROGRAMME", "JOINED", "INPUT", "STRATEGY", "FEET", "AGENT", "VALID",
    "BIN", "MODERN", "SENIOR", "IRELAND", "TEACHING", "DOOR", "GRAND", "TESTING", "TRIAL", "CHARGE", "UNITS", "INSTEAD",
    "CANADIAN", "COOL", "NORMAL", "WROTE", "ENTERPRISE", "SHIPS", "ENTIRE", "EDUCATIONAL", "MD", "LEADING", "METAL", "POSITIVE",
    "FL", "FITNESS", "CHINESE", "OPINION", "MB", "ASIA", "FOOTBALL", "ABSTRACT", "USES", "OUTPUT", "FUNDS", "MR",
    "GREATER", "LIKELY", "DEVELOP", "EMPLOYEES", "ARTISTS", "ALTERNATIVE", "PROCESSING", "RESPONSIBILITY", "RESOLUTION", "JAVA", "GUEST", "SEEMS",
    "PUBLICATION", "PASS", "RELATIONS", "TRUST", "VAN", "CONTAINS", "SESSION", "MULTI", "PHOTOGRAPHY", "REPUBLIC", "FEES", "COMPONENTS",
    "VACATION", "CENTURY", "ACADEMIC", "ASSISTANCE", "COMPLETED", "SKIN", "GRAPHICS", "INDIAN", "PREV", "ADS", "MARY", "IL",
    "EXPECTED", "RING", "GRADE", "DATING", "PACIFIC", "MOUNTAIN", "ORGANIZATIONS", "POP", "FILTER", "MAILING", "VEHICLE", "LONGER",
    "CONSIDER", "INT", "NORTHERN", "BEHIND", "PANEL", "FLOOR", "GERMAN", "BUYING", "MATCH", "PROPOSED", "DEFAULT", "REQUIRE",
    "IRAQ", "BOYS", "OUTDOOR", "DEEP", "OTHERWISE", "ALLOWS", "REST", "PROTEIN", "PLANT", "REPORTED", "HIT", "TRANSPORTATION",
    "MM", "POOL", "MINI", "POLITICS", "PARTNER", "DISCLAIMER", "AUTHORS", "BOARDS", "FACULTY", "PARTIES", "FISH", "MEMBERSHIP",
    "MISSION", "EYE", "STRING", "SENSE", "MODIFIED", "PACK", "RELEASED", "STAGE", "INTERNAL", "GOODS", "RECOMMENDED", "BORN",
    "UNLESS", "RICHARD", "DETAILED", "JAPANESE", "RACE", "APPROVED", "BACKGROUND", "TARGET", "EXCEPT", "CHARACTER", "USB", "MAINTENANCE",
    "ABILITY", "MAYBE", "FUNCTIONS", "ED", "MOVING", "BRANDS", "PLACES", "PHP", "PRETTY", "TRADEMARKS", "PHENTERMINE", "SPAIN",
    "SOUTHERN", "YOURSELF", "ETC", "WINTER", "BATTERY", "YOUTH", "PRESSURE", "SUBMITTED", "BOSTON", "DEBT", "KEYWORDS", "MEDIUM",
    "TELEVISION", "INTERESTED", "CORE", "BREAK", "PURPOSES", "THROUGHOUT", "SETS", "DANCE", "WOOD", "MSN", "ITSELF", "DEFINED",
    "PAPERS", "PLAYING", "AWARDS", "FEE", "STUDIO", "READER", "VIRTUAL", "DEVICE", "ESTABLISHED", "ANSWERS", "RENT", "LAS",
    "REMOTE", "DARK", "PROGRAMMING", "EXTERNAL", "APPLE", "LE", "REGARDING", "INSTRUCTIONS", "MIN", "OFFERED", "THEORY", "ENJOY",
    "REMOVE", "AID", "SURFACE", "MINIMUM", "VISUAL", "HOST", "VARIETY", "TEACHERS", "ISBN", "MARTIN", "MANUAL", "BLOCK",
    "SUBJECTS", "AGENTS", "INCREASED", "REPAIR", "FAIR", "CIVIL", "STEEL", "UNDERSTANDING", "SONGS", "FIXED", "BEGINNING", "HANDS",
    "ASSOCIATES", "FINALLY", "AZ", "UPDATES", "DESKTOP", "CLASSES", "PARIS", "OHIO", "GETS", "SECTOR", "CAPACITY", "REQUIRES",
    "JERSEY", "UN", "FAT", "FULLY", "ELECTRIC", "SAW", "INSTRUMENTS", "QUOTES", "OFFICER", "DRIVER", "BUSINESSES", "DEAD",
    "RESPECT", "UNKNOWN", "SPECIFIED", "RESTAURANT", "MIKE", "TRIP", "PST", "WORTH", "MI", "PROCEDURES", "POOR", "EYES",
    "RELATIONSHIP", "WORKERS", "FARM", "GEORGIA", "PEACE", "TRADITIONAL", "CAMPUS", "TOM", "SHOWING", "CREATIVE", "COAST", "BENEFIT",
    "PROGRESS", "FUNDING", "DEVICES", "LORD", "GRANT", "SUB", "AGREE", "FICTION", "HEAR", "SOMETIMES", "WATCHES", "CAREERS",
    "BEYOND", "GOES", "FAMILIES", "LED", "MUSEUM", "THEMSELVES", "FAN", "TRANSPORT", "INTERESTING", "BLOGS", "WIFE", "EVALUATION",
    "ACCEPTED", "FORMER", "IMPLEMENTATION", "TEN", "HITS", "ZONE", "COMPLEX", "TH", "CAT", "GALLERIES", "REFERENCES", "DIE",
    "PRESENTED", "JACK", "FLAT", "FLOW", "AGENCIES", "LITERATURE", "RESPECTIVE", "PARENT", "SPANISH", "MICHIGAN", "COLUMBIA", "SETTING",
    "DR", "SCALE", "STAND", "ECONOMY", "HIGHEST", "HELPFUL", "MONTHLY", "CRITICAL", "FRAME", "MUSICAL", "DEFINITION", "SECRETARY",
    "ANGELES", "NETWORKING", "PATH", "AUSTRALIAN", "EMPLOYEE", "CHIEF", "GIVES", "KB", "BOTTOM", "MAGAZINES", "PACKAGES", "DETAIL",
    "FRANCISCO", "LAWS", "CHANGED", "PET", "HEARD", "BEGIN", "INDIVIDUALS", "COLORADO", "ROYAL", "CLEAN", "SWITCH", "RUSSIAN",
    "LARGEST", "AFRICAN", "GUY", "TITLES", "RELEVANT", "GUIDELINES", "JUSTICE", "CONNECT", "BIBLE", "DEV", "CUP", "BASKET",
    "APPLIED", "WEEKLY", "VOL", "INSTALLATION", "DESCRIBED", "DEMAND", "PP", "SUITE", "VEGAS", "NA", "SQUARE", "CHRIS",
    "ATTENTION", "ADVANCE", "SKIP", "DIET", "ARMY", "AUCTION", "GEAR", "LEE", "OS", "DIFFERENCE", "ALLOWED", "CORRECT",
    "CHARLES", "NATION", "SELLING", "LOTS", "PIECE", "SHEET", "FIRM", "SEVEN", "OLDER", "ILLINOIS", "REGULATIONS", "ELEMENTS",
    "SPECIES", "JUMP", "CELLS", "MODULE", "RESORT", "FACILITY", "RANDOM", "PRICING", "DVDS", "CERTIFICATE", "MINISTER", "MOTION",
    "LOOKS", "FASHION", "DIRECTIONS", "VISITORS", "DOCUMENTATION", "MONITOR", "TRADING", "FOREST", "CALLS", "WHOSE", "COVERAGE", "COUPLE",
    "GIVING", "CHANCE", "VISION", "BALL", "ENDING", "CLIENTS", "ACTIONS", "DISCUSS", "ACCEPT", "AUTOMOTIVE", "NAKED", "GOAL",
    "SUCCESSFUL", "SOLD", "WIND", "COMMUNITIES", "CLINICAL", "SITUATION", "SCIENCES", "MARKETS", "LOWEST", "HIGHLY", "PUBLISHING", "APPEAR",
    "DEVELOPING", "LIVES", "CURRENCY", "LEATHER", "DETERMINE", "TEMPERATURE", "PALM", "ANNOUNCEMENTS", "PATIENT", "ACTUAL", "HISTORICAL", "STONE",
    "BOB", "COMMERCE", "RINGTONES", "PERHAPS", "PERSONS", "DIFFICULT", "SCIENTIFIC", "SATELLITE", "FIT", "TESTS", "VILLAGE", "ACCOUNTS",
    "AMATEUR", "EX", "MET", "XBOX", "PARTICULARLY", "FACTORS", "WWW", "SETTINGS", "BUYER", "CULTURAL", "STEVE", "EASILY",
    "ORAL", "FORD", "POSTER", "EDGE", "FUNCTIONAL", "ROOT", "AU", "FI", "CLOSED", "HOLIDAYS", "ICE", "PINK",
    "ZEALAND", "BALANCE", "MONITORING", "GRADUATE", "REPLIES", "SHOT", "NC", "ARCHITECTURE", "INITIAL", "LABEL", "THINKING", "SCOTT",
    "LLC", "SEC", "RECOMMEND", "CANON", "LEAGUE", "WASTE", "MINUTE", "PROVIDER", "OPTIONAL", "DICTIONARY", "ACCOUNTING", "MANUFACTURING",
    "SECTIONS", "CHAIR", "FISHING", "EFFORT", "PHASE", "FIELDS", "BAG", "FANTASY", "PO", "LETTERS", "MOTOR", "VA",
    "PROFESSOR", "CONTEXT", "INSTALL", "SHIRT", "APPAREL", "GENERALLY", "CONTINUED", "FOOT", "MASS", "CRIME", "COUNT", "BREAST",
    "TECHNIQUES", "IBM", "RD", "JOHNSON", "SC", "QUICKLY", "DOLLARS", "WEBSITES", "RELIGION", "CLAIM", "DRIVING", "PERMISSION",
    "SURGERY", "PATCH", "HEAT", "WILD", "MEASURES", "GENERATION", "KANSAS", "MISS", "CHEMICAL", "TASK", "REDUCE", "BROUGHT",
    "HIMSELF", "NOR", "COMPONENT", "ENABLE", "EXERCISE", "BUG", "SANTA", "MID", "GUARANTEE", "LEADER", "DIAMOND", "ISRAEL",
    "SE", "PROCESSES", "SOFT", "SERVERS", "ALONE", "MEETINGS", "SECONDS", "JONES", "ARIZONA", "KEYWORD", "INTERESTS", "FLIGHT",
    "CONGRESS", "FUEL", "USERNAME", "WALK", "PRODUCED", "ITALIAN", "PAPERBACK", "CLASSIFIEDS", "SUPPORTED", "POCKET", "SAINT", "ROSE",
    "FREEDOM", "ARGUMENT", "COMPETITION", "CREATING", "JIM", "DRUGS", "JOINT", "PREMIUM", "PROVIDERS", "FRESH", "CHARACTERS", "ATTORNEY",
    "UPGRADE", "DI", "FACTOR", "GROWING", "THOUSANDS", "KM", "STREAM", "APARTMENTS", "PICK", "HEARING", "EASTERN", "AUCTIONS",
    "THERAPY", "ENTRIES", "DATES", "GENERATED", "SIGNED", "UPPER", "ADMINISTRATIVE", "SERIOUS", "PRIME", "SAMSUNG", "LIMIT", "BEGAN",
    "LOUIS", "STEPS", "ERRORS", "SHOPS", "DEL", "EFFORTS", "INFORMED", "GA", "AC", "THOUGHTS", "CREEK", "FT",
    "WORKED", "QUANTITY", "URBAN", "PRACTICES", "SORTED", "REPORTING", "ESSENTIAL", "MYSELF", "TOURS", "PLATFORM", "LOAD", "AFFILIATE",
    "LABOR", "IMMEDIATELY", "ADMIN", "NURSING", "DEFENSE", "MACHINES", "DESIGNATED", "TAGS", "HEAVY", "COVERED", "RECOVERY", "JOE",
    "GUYS", "INTEGRATED", "CONFIGURATION", "MERCHANT", "COMPREHENSIVE", "EXPERT", "UNIVERSAL", "PROTECT", "DROP", "SOLID", "CDS", "PRESENTATION",
    "LANGUAGES", "BECAME", "ORANGE", "COMPLIANCE", "VEHICLES", "PREVENT", "THEME", "RICH", "IM", "CAMPAIGN", "MARINE", "IMPROVEMENT",
    "VS", "GUITAR", "FINDING", "PENNSYLVANIA", "EXAMPLES", "IPOD", "SAYING", "SPIRIT", "AR", "CLAIMS", "CHALLENGE", "MOTOROLA",
    "ACCEPTANCE", "STRATEGIES", "MO", "SEEM", "AFFAIRS", "TOUCH", "INTENDED", "TOWARDS", "SA", "GOALS", "HIRE", "ELECTION",
    "SUGGEST", "BRANCH", "CHARGES", "SERVE", "AFFILIATES", "REASONS", "MAGIC", "MOUNT", "SMART", "TALKING", "GAVE", "ONES",
    "LATIN", "MULTIMEDIA", "XP", "AVOID", "CERTIFIED", "MANAGE", "CORNER", "RANK", "COMPUTING", "OREGON", "ELEMENT", "BIRTH",
    "VIRUS", "ABUSE", "INTERACTIVE", "REQUESTS", "SEPARATE", "QUARTER", "PROCEDURE", "LEADERSHIP", "TABLES", "DEFINE", "RACING", "RELIGIOUS",
    "FACTS", "BREAKFAST", "KONG", "COLUMN", "PLANTS", "FAITH", "CHAIN", "DEVELOPER", "IDENTIFY", "AVENUE", "MISSING", "DIED",
    "APPROXIMATELY", "DOMESTIC", "SITEMAP", "RECOMMENDATIONS", "MOVED", "HOUSTON", "REACH", "COMPARISON", "MENTAL", "VIEWED", "MOMENT", "EXTENDED",
    "SEQUENCE", "INCH", "ATTACK", "CENTERS", "OPENING", "DAMAGE", "LAB", "RESERVE", "RECIPES", "CVS", "GAMMA", "PLASTIC",
    "PRODUCE", "SNOW", "PLACED", "TRUTH", "COUNTER", "FAILURE", "FOLLOWS", "EU", "WEEKEND", "DOLLAR", "CAMP", "ONTARIO",
    "AUTOMATICALLY", "DES", "MINNESOTA", "FILMS", "BRIDGE", "NATIVE", "FILL", "WILLIAMS", "MOVEMENT", "PRINTING", "BASEBALL", "OWNED",
    "APPROVAL", "DRAFT", "CHART", "PLAYED", "CONTACTS", "CC", "JESUS", "READERS", "CLUBS", "LCD", "WA", "JACKSON",
    "EQUAL", "ADVENTURE", "MATCHING", "OFFERING", "SHIRTS", "PROFIT", "LEADERS", "POSTERS", "INSTITUTIONS", "ASSISTANT", "VARIABLE", "AVE",
    "DJ", "ADVERTISEMENT", "EXPECT", "PARKING", "HEADLINES", "COMPARED", "DETERMINED", "WHOLESALE", "WORKSHOP", "RUSSIA", "GONE", "CODES",
    "KINDS", "EXTENSION", "SEATTLE", "STATEMENTS", "GOLDEN", "COMPLETELY", "TEAMS", "FORT", "CM", "WI", "LIGHTING", "SENATE",
    "FORCES", "FUNNY", "GENE", "TURNED", "PORTABLE", "TRIED", "ELECTRICAL", "APPLICABLE", "DISC", "RETURNED", "PATTERN", "CT",
    "BOAT", "NAMED", "THEATRE", "LASER", "EARLIER", "MANUFACTURERS", "SPONSOR", "CLASSICAL", "ICON", "WARRANTY", "DEDICATED", "INDIANA",
    "DIRECTION", "HARRY", "BASKETBALL", "OBJECTS", "ENDS", "DELETE", "ASSEMBLY", "NUCLEAR", "TAXES", "MOUSE", "SIGNAL", "CRIMINAL",
    "ISSUED", "BRAIN", "SEXUAL", "WISCONSIN", "POWERFUL", "DREAM", "OBTAINED", "FALSE", "DA", "CAST", "FLOWER", "FELT",
    "PERSONNEL", "PASSED", "SUPPLIED", "IDENTIFIED", "FALLS", "PIC", "SOUL", "AIDS", "OPINIONS", "PROMOTE", "STATED", "STATS",
    "HAWAII", "PROFESSIONALS", "APPEARS", "CARRY", "FLAG", "DECIDED", "NJ", "COVERS", "HR", "EM", "ADVANTAGE", "DESIGNS",
    "MAINTAIN", "TOURISM", "PRIORITY", "NEWSLETTERS", "ADULTS", "CLIPS", "SAVINGS", "IV", "GRAPHIC", "ATOM", "PAYMENTS", "RW",
    "ESTIMATED", "BINDING", "BRIEF", "ENDED", "WINNING", "EIGHT", "ANONYMOUS", "IRON", "STRAIGHT", "SCRIPT", "SERVED", "WANTS",
    "MISCELLANEOUS", "PREPARED", "VOID", "DINING", "ALERT", "INTEGRATION", "ATLANTA", "DAKOTA", "TAG", "INTERVIEW", "MIX", "FRAMEWORK",
    "DISK", "INSTALLED", "QUEEN", "VHS", "CREDITS", "CLEARLY", "FIX", "HANDLE", "SWEET", "DESK", "CRITERIA", "PUBMED",
    "DAVE", "MASSACHUSETTS", "DIEGO", "HONG", "VICE", "ASSOCIATE", "NE", "TRUCK", "BEHAVIOR", "ENLARGE", "RAY", "FREQUENTLY",
    "REVENUE", "MEASURE", "CHANGING", "VOTES", "DU", "DUTY", "LOOKED", "DISCUSSIONS", "BEAR", "GAIN", "FESTIVAL", "LABORATORY",
    "OCEAN", "FLIGHTS", "EXPERTS", "SIGNS", "LACK", "DEPTH", "IOWA", "WHATEVER", "LOGGED", "VINTAGE", "EXACTLY", "DRY",
    "EXPLORE", "MARYLAND", "SPA", "CONCEPT", "NEARLY", "ELIGIBLE", "CHECKOUT", "REALITY", "FORGOT", "HANDLING", "ORIGIN", "KNEW",
    "GAMING", "FEEDS", "BILLION", "DESTINATION", "SCOTLAND", "FASTER", "INTELLIGENCE", "DALLAS", "BOUGHT", "CON", "UPS", "NATIONS",
    "ROUTE", "FOLLOWED", "SPECIFICATIONS", "BROKEN", "TRIPADVISOR", "FRANK", "ALASKA", "ZOOM", "BLOW", "BATTLE", "RESIDENTIAL", "ANIME",
    "DECISIONS", "INDUSTRIES", "PROTOCOL", "QUERY", "CLIP", "PARTNERSHIP", "EDITORIAL", "NT", "EXPRESSION", "ES", "EQUITY", "PROVISIONS",
    "SPEECH", "WIRE", "PRINCIPLES", "SUGGESTIONS", "RURAL", "SHARED", "SOUNDS", "REPLACEMENT", "TAPE", "STRATEGIC", "JUDGE", "SPAM",
    "ECONOMICS", "ACID", "BYTES", "CENT", "FORCED", "COMPATIBLE", "FIGHT", "APARTMENT", "HEIGHT", "NULL", "ZERO", "SPEAKER",
    "FILED", "GB", "NETHERLANDS", "OBTAIN", "BC", "CONSULTING", "RECREATION", "OFFICES", "DESIGNER", "REMAIN", "MANAGED", "PR",
    "FAILED", "MARRIAGE", "ROLL", "KOREA", "BANKS", "FR", "PARTICIPANTS", "SECRET", "BATH", "AA", "KELLY", "LEADS",
    "NEGATIVE", "AUSTIN", "FAVORITES", "TORONTO", "THEATER", "SPRINGS", "MISSOURI", "ANDREW", "VAR", "PERFORM", "HEALTHY", "TRANSLATION",
    "ESTIMATES", "FONT", "ASSETS", "INJURY", "MT", "JOSEPH", "MINISTRY", "DRIVERS", "LAWYER", "FIGURES", "MARRIED", "PROTECTED",
    "PROPOSAL", "SHARING", "PHILADELPHIA", "PORTAL", "WAITING", "BIRTHDAY", "BETA", "FAIL", "GRATIS", "BANKING", "OFFICIALS", "BRIAN",
    "TOWARD", "WON", "SLIGHTLY", "ASSIST", "CONDUCT", "CONTAINED", "LINGERIE", "LEGISLATION", "CALLING", "PARAMETERS", "JAZZ", "SERVING",
    "BAGS", "PROFILES", "MIAMI", "COMICS", "MATTERS", "HOUSES", "DOC", "POSTAL", "RELATIONSHIPS", "TENNESSEE", "WEAR", "CONTROLS",
    "BREAKING", "COMBINED", "ULTIMATE", "WALES", "REPRESENTATIVE", "FREQUENCY", "INTRODUCED", "MINOR", "FINISH", "DEPARTMENTS", "RESIDENTS", "NOTED",
    "DISPLAYED", "MOM", "REDUCED", "PHYSICS", "RARE", "SPENT", "PERFORMED", "EXTREME", "SAMPLES", "DAVIS", "DANIEL", "BARS",
    "REVIEWED", "ROW", "OZ", "FORECAST", "REMOVED", "HELPS", "SINGLES", "ADMINISTRATOR", "CYCLE", "AMOUNTS", "CONTAIN", "ACCURACY",
    "DUAL", "RISE", "USD", "MG", "BIRD", "PHARMACY", "BRAZIL", "CREATION", "STATIC", "SCENE", "HUNTER", "ADDRESSES",
    "LADY", "CRYSTAL", "FAMOUS", "WRITER", "CHAIRMAN", "VIOLENCE", "FANS", "OKLAHOMA", "SPEAKERS", "ACADEMY", "DYNAMIC", "GENDER",
    "PERMANENT", "AGRICULTURE", "DELL", "CLEANING", "CONSTITUTES", "PORTFOLIO", "PRACTICAL", "DELIVERED", "COLLECTIBLES", "INFRASTRUCTURE", "EXCLUSIVE", "SEAT",
    "CONCERNS", "VENDOR", "ORIGINALLY", "INTEL", "UTILITIES", "PHILOSOPHY", "REGULATION", "OFFICERS", "REDUCTION", "AIM", "BIDS", "REFERRED",
    "SUPPORTS", "NUTRITION", "RECORDING", "REGIONS", "JUNIOR", "TOLL", "LES", "CAPE", "ANN", "RINGS", "MEANING", "TIP",
    "SECONDARY", "WONDERFUL", "LADIES", "HENRY", "TICKET", "ANNOUNCED", "GUESS", "AGREED", "PREVENTION", "WHOM", "SKI", "SOCCER",
    "MATH", "IMPORT", "POSTING", "PRESENCE", "INSTANT", "MENTIONED", "AUTOMATIC", "HEALTHCARE", "VIEWING", "MAINTAINED", "CH", "INCREASING",
    "MAJORITY", "CONNECTED", "CHRIST", "DAN", "DOGS", "SD", "DIRECTORS", "ASPECTS", "AUSTRIA", "AHEAD", "MOON", "PARTICIPATION",
    "SCHEME", "UTILITY", "PREVIEW", "FLY", "MANNER", "MATRIX", "CONTAINING", "COMBINATION", "DEVEL", "AMENDMENT", "DESPITE", "STRENGTH",
    "GUARANTEED", "TURKEY", "LIBRARIES", "PROPER", "DISTRIBUTED", "DEGREES", "SINGAPORE", "ENTERPRISES", "DELTA", "FEAR", "SEEKING", "INCHES",
    "PHOENIX", "RS", "CONVENTION", "SHARES", "PRINCIPAL", "DAUGHTER", "STANDING", "COMFORT", "COLORS", "WARS", "CISCO", "ORDERING",
    "KEPT", "ALPHA", "APPEAL", "CRUISE", "BONUS", "CERTIFICATION", "PREVIOUSLY", "BOOKMARK", "BUILDINGS", "SPECIALS", "BEAT", "DISNEY",
    "HOUSEHOLD", "BATTERIES", "ADOBE", "SMOKING", "BBC", "BECOMES", "DRIVES", "ARMS", "ALABAMA", "IMPROVED", "TREES", "AVG",
    "ACHIEVE", "POSITIONS", "DRESS", "SUBSCRIPTION", "DEALER", "CONTEMPORARY", "SKY", "UTAH", "NEARBY", "ROM", "CARRIED", "HAPPEN",
    "EXPOSURE", "PANASONIC", "HIDE", "PERMALINK", "SIGNATURE", "GAMBLING", "REFER", "MILLER", "PROVISION", "OUTDOORS", "CLOTHES", "CAUSED",
    "LUXURY", "BABES", "FRAMES", "CERTAINLY", "INDEED", "NEWSPAPER", "TOY", "CIRCUIT", "LAYER", "PRINTED", "REMOVAL", "EASIER",
    "SRC", "LIABILITY", "TRADEMARK", "HIP", "PRINTERS", "FAQS", "NINE", "ADDING", "KENTUCKY", "MOSTLY", "ERIC", "SPOT",
    "TAYLOR", "TRACKBACK", "PRINTS", "SPEND", "FACTORY", "INTERIOR", "REVISED", "GROW", "AMERICANS", "OPTICAL", "PROMOTION", "RELATIVE",
    "AMAZING", "CLOCK", "DOT", "HIV", "IDENTITY", "SUITES", "CONVERSION", "FEELING", "HIDDEN", "REASONABLE", "VICTORIA", "SERIAL",
    "RELIEF", "REVISION", "BROADBAND", "INFLUENCE", "RATIO", "PDA", "IMPORTANCE", "RAIN", "ONTO", "DSL", "PLANET", "WEBMASTER",
    "COPIES", "RECIPE", "ZUM", "PERMIT", "SEEING", "PROOF", "DNA", "DIFF", "TENNIS", "BASS", "PRESCRIPTION", "BEDROOM",
    "EMPTY", "INSTANCE", "HOLE", "PETS", "RIDE", "LICENSED", "ORLANDO", "SPECIFICALLY", "TIM", "BUREAU", "MAINE", "SQL",
    "REPRESENT", "CONSERVATION", "PAIR", "IDEAL", "SPECS", "RECORDED", "DON", "PIECES", "FINISHED", "PARKS", "DINNER", "LAWYERS",
    "SYDNEY", "STRESS", "CREAM", "SS", "RUNS", "TRENDS", "YEAH", "DISCOVER", "AP", "PATTERNS", "BOXES", "LOUISIANA",
    "HILLS", "JAVASCRIPT", "FOURTH", "NM", "ADVISOR", "MN", "MARKETPLACE", "ND", "EVIL", "AWARE", "WILSON", "SHAPE",
    "EVOLUTION", "IRISH", "CERTIFICATES", "OBJECTIVES", "STATIONS", "SUGGESTED", "GPS", "OP", "REMAINS", "ACC", "GREATEST", "FIRMS",
    "CONCERNED", "EURO", "OPERATOR", "STRUCTURES", "GENERIC", "ENCYCLOPEDIA", "USAGE", "CAP", "INK", "CHARTS", "CONTINUING", "MIXED",
    "CENSUS", "INTERRACIAL", "PEAK", "TN", "COMPETITIVE", "EXIST", "WHEEL", "TRANSIT", "SUPPLIERS", "SALT", "COMPACT", "POETRY",
    "LIGHTS", "TRACKING", "ANGEL", "BELL",
]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("GestureSpeak AI — Real-Time ASL Translator")
        self.geometry("1200x730")
        self.minsize(1040, 660)
        self.configure(fg_color=BG_APP)

        # Initialize core components
        self.hands = init_mediapipe_hands()
        self.predictor = GesturePredictor()
        self.speech_engine = SpeechEngine()
        self.cap = None
        self.is_running = False
        self.typing_enabled = True
        self.guide_window = None

        self.current_sentence = ""
        self.last_predicted_char = ""
        self.prediction_confidence = 0.0
        self.frames_since_last_action = 0
        self.action_cooldown = 30  # ~1 second at 30 fps
        self.last_added_char = ""

        # Stability & Animation tracking
        self.current_pending_char = ""
        self.pending_char_frames = 0
        self.required_stable_frames = 10  # ~0.33s steady hold
        self._anim_tick = 0
        self._displayed_conf = 0.0
        self._flash_until = 0.0

        self.prev_time = 0
        self._setup_ui()
        self.bind("<Key-p>", lambda e: self.toggle_typing())
        self.bind("<Key-P>", lambda e: self.toggle_typing())
        self._animate_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # =====================================================================
        # TOP HEADER BAR
        # =====================================================================
        self.header_frame = ctk.CTkFrame(
            self, fg_color=BG_CARD, corner_radius=14,
            border_width=1, border_color=BORDER_SUBTLE, height=64
        )
        self.header_frame.grid(row=0, column=0, padx=18, pady=(16, 10), sticky="ew")
        self.header_frame.grid_columnconfigure(0, weight=1)

        title_box = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        title_box.grid(row=0, column=0, padx=18, pady=10, sticky="w")

        ctk.CTkLabel(
            title_box, text="GestureSpeak",
            font=("Segoe UI", 23, "bold"), text_color="#38BDF8"
        ).pack(side="left")

        ctk.CTkLabel(
            title_box, text="  SIGN TO VOICE",
            font=("Segoe UI", 11, "bold"), text_color="#C7D2FE",
            fg_color="#312E81", corner_radius=8, padx=9, pady=2
        ).pack(side="left", padx=(10, 0), pady=(2, 0))

        right_hdr = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        right_hdr.grid(row=0, column=1, padx=18, pady=10, sticky="e")

        self.guide_btn = ctk.CTkButton(
            right_hdr, text="ASL Guide (?)", height=32, width=118, corner_radius=16,
            fg_color="#451A03", hover_color="#78350F", text_color="#FCD34D",
            border_width=1, border_color="#B45309",
            font=("Segoe UI", 12, "bold"), command=self.open_asl_guide
        )
        self.guide_btn.pack(side="left", padx=(0, 10))

        self.status_pill = ctk.CTkLabel(
            right_hdr, text="  ●  STANDBY  ",
            font=("Segoe UI", 12, "bold"),
            fg_color=BG_INNER, text_color=TEXT_MUTED,
            corner_radius=20, height=32
        )
        self.status_pill.pack(side="left")

        # =====================================================================
        # MAIN CONTENT AREA (LEFT VIDEO + RIGHT DASHBOARD)
        # =====================================================================
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=1, column=0, padx=18, pady=(0, 16), sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=3)
        self.main_frame.grid_columnconfigure(1, weight=2)
        self.main_frame.grid_rowconfigure(0, weight=1)

        # --- LEFT: VIDEO STREAM CARD ---
        self.video_card = ctk.CTkFrame(
            self.main_frame, fg_color=BG_CARD, corner_radius=16,
            border_width=1, border_color=BORDER_SUBTLE
        )
        self.video_card.grid(row=0, column=0, padx=(0, 12), sticky="nsew")
        self.video_card.grid_rowconfigure(0, weight=1)
        self.video_card.grid_columnconfigure(0, weight=1)

        self.video_inner = ctk.CTkFrame(
            self.video_card, fg_color="#050811", corner_radius=12,
            border_width=1, border_color="#1E293B"
        )
        self.video_inner.grid(row=0, column=0, padx=14, pady=(14, 8), sticky="nsew")
        self.video_inner.grid_rowconfigure(0, weight=1)
        self.video_inner.grid_columnconfigure(0, weight=1)

        self.video_label = ctk.CTkLabel(
            self.video_inner,
            text="✋  Ready to Translate\n\nClick 'Start Camera' below to begin live sign recognition",
            font=("Segoe UI", 16, "bold"), text_color="#94A3B8"
        )
        self.video_label.grid(row=0, column=0, padx=8, pady=8)

        # Bottom Guide Strip under Video
        self.guide_strip = ctk.CTkFrame(self.video_card, fg_color=BG_INNER, corner_radius=10, height=40)
        self.guide_strip.grid(row=1, column=0, padx=14, pady=(0, 14), sticky="ew")
        ctk.CTkLabel(
            self.guide_strip,
            text="Left Hand: Letters (A–Z)   •   Right Hand: Space / Delete / Clear   •   Hold 0.3s to Type",
            font=("Segoe UI", 12, "bold"), text_color="#CBD5E1"
        ).pack(pady=8)

        # --- RIGHT: CONTROL DASHBOARD ---
        self.control_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.control_frame.grid(row=0, column=1, sticky="nsew")
        self.control_frame.grid_columnconfigure(0, weight=1)
        self.control_frame.grid_rowconfigure(1, weight=1)

        # 1) LIVE PREDICTION HERO CARD (SPLIT TILE + METERS)
        self.pred_card = ctk.CTkFrame(
            self.control_frame, fg_color=BG_CARD, corner_radius=16,
            border_width=1, border_color=BORDER_SUBTLE
        )
        self.pred_card.grid(row=0, column=0, pady=(0, 12), sticky="ew")
        self.pred_card.grid_columnconfigure(0, weight=1)

        pred_top = ctk.CTkFrame(self.pred_card, fg_color="transparent")
        pred_top.pack(fill="x", padx=18, pady=(14, 6))
        ctk.CTkLabel(
            pred_top, text="LIVE PREDICTION",
            font=("Segoe UI", 11, "bold"), text_color="#A5B4FC"
        ).pack(side="left")

        self.hand_status_label = ctk.CTkLabel(
            pred_top, text="Waiting for Hand",
            font=("Segoe UI", 12, "bold"), text_color=TEXT_MUTED,
            fg_color=BG_INNER, corner_radius=10, padx=10, pady=2
        )
        self.hand_status_label.pack(side="right")

        # Split Hero Row: Character Tile (Left) + Meters (Right)
        hero_row = ctk.CTkFrame(self.pred_card, fg_color="transparent")
        hero_row.pack(fill="x", padx=18, pady=(4, 16))
        hero_row.grid_columnconfigure(1, weight=1)

        self.char_badge = ctk.CTkFrame(
            hero_row, fg_color=BG_INNER, corner_radius=16,
            border_width=2, border_color=BORDER_SUBTLE, width=132, height=116
        )
        self.char_badge.grid(row=0, column=0, padx=(0, 16), sticky="n")
        self.char_badge.pack_propagate(False)

        self.pred_char_label = ctk.CTkLabel(
            self.char_badge, text="—",
            font=("Segoe UI", 48, "bold"), text_color="#38BDF8"
        )
        self.pred_char_label.pack(expand=True)

        meters_col = ctk.CTkFrame(hero_row, fg_color="transparent")
        meters_col.grid(row=0, column=1, sticky="nsew")

        # Confidence Meter
        conf_row = ctk.CTkFrame(meters_col, fg_color="transparent")
        conf_row.pack(fill="x", pady=(4, 4))
        ctk.CTkLabel(
            conf_row, text="Confidence", font=("Segoe UI", 12, "bold"), text_color=TEXT_MUTED
        ).pack(side="left")
        self.conf_label = ctk.CTkLabel(
            conf_row, text="0%", font=("Segoe UI", 13, "bold"), text_color=TEXT_PRIMARY
        )
        self.conf_label.pack(side="right")

        self.conf_progressbar = ctk.CTkProgressBar(
            meters_col, height=11, corner_radius=6,
            fg_color=BG_INNER, progress_color=ACCENT_BLUE
        )
        self.conf_progressbar.pack(fill="x", pady=(0, 14))
        self.conf_progressbar.set(0)

        # Hold Stability Meter
        hold_row = ctk.CTkFrame(meters_col, fg_color="transparent")
        hold_row.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(
            hold_row, text="Hold to Type (0.3s)", font=("Segoe UI", 12, "bold"), text_color=TEXT_MUTED
        ).pack(side="left")
        self.hold_label = ctk.CTkLabel(
            hold_row, text="0 / 10", font=("Segoe UI", 12, "bold"), text_color=ACCENT_GREEN
        )
        self.hold_label.pack(side="right")

        self.hold_progressbar = ctk.CTkProgressBar(
            meters_col, height=11, corner_radius=6,
            fg_color=BG_INNER, progress_color=ACCENT_GREEN
        )
        self.hold_progressbar.pack(fill="x")
        self.hold_progressbar.set(0)

        # 2) SENTENCE BUILDER CARD
        self.sentence_card = ctk.CTkFrame(
            self.control_frame, fg_color=BG_CARD, corner_radius=16,
            border_width=1, border_color=BORDER_SUBTLE
        )
        self.sentence_card.grid(row=1, column=0, pady=(0, 12), sticky="nsew")
        self.sentence_card.grid_rowconfigure(1, weight=1)
        self.sentence_card.grid_columnconfigure(0, weight=1)

        sent_top = ctk.CTkFrame(self.sentence_card, fg_color="transparent")
        sent_top.grid(row=0, column=0, padx=18, pady=(14, 6), sticky="ew")
        ctk.CTkLabel(
            sent_top, text="TRANSLATED SENTENCE",
            font=("Segoe UI", 11, "bold"), text_color="#34D399"
        ).pack(side="left")

        self.typing_btn = ctk.CTkButton(
            sent_top, text="● Live Typing: ON (P)", height=26, width=155, corner_radius=13,
            fg_color="#064E3B", hover_color="#065F46", text_color="#6EE7B7",
            font=("Segoe UI", 11, "bold"), command=self.toggle_typing
        )
        self.typing_btn.pack(side="right")

        self.sentence_textbox = ctk.CTkTextbox(
            self.sentence_card, font=("Segoe UI", 20, "bold"),
            fg_color=BG_INNER, text_color=TEXT_PRIMARY,
            border_width=1, border_color=BORDER_SUBTLE, corner_radius=12
        )
        self.sentence_textbox.grid(row=1, column=0, padx=18, pady=(0, 8), sticky="nsew")
        self.sentence_textbox.configure(state="disabled")

        # Keyboard-style Word Suggestions Row (only visible while typing a word)
        self.suggest_frame = ctk.CTkFrame(self.sentence_card, fg_color="transparent")
        self.suggest_frame.grid(row=2, column=0, padx=18, pady=(0, 8), sticky="ew")
        self.suggest_buttons = []
        for idx in range(3):
            btn = ctk.CTkButton(
                self.suggest_frame, text="", height=28, corner_radius=14,
                fg_color="#172554", hover_color="#1D4ED8", text_color="#93C5FD",
                font=("Segoe UI", 11, "bold"),
                command=lambda i=idx: self.apply_suggestion(i)
            )
            self.suggest_buttons.append(btn)
        self._refresh_suggestions()

        # Quick edit buttons inside Sentence card
        quick_row = ctk.CTkFrame(self.sentence_card, fg_color="transparent")
        quick_row.grid(row=3, column=0, padx=18, pady=(0, 14), sticky="ew")
        quick_row.grid_columnconfigure((0, 1, 2), weight=1)

        ctk.CTkButton(
            quick_row, text="+ Space", height=34, corner_radius=8,
            fg_color="#0C4A6E", hover_color="#0369A1", text_color="#7DD3FC",
            font=("Segoe UI", 12, "bold"),
            command=lambda: self.process_prediction("Space")
        ).grid(row=0, column=0, padx=(0, 5), sticky="ew")

        ctk.CTkButton(
            quick_row, text="⌫ Backspace", height=34, corner_radius=8,
            fg_color="#451A03", hover_color="#78350F", text_color="#FCD34D",
            font=("Segoe UI", 12, "bold"),
            command=lambda: self.process_prediction("Delete")
        ).grid(row=0, column=1, padx=5, sticky="ew")

        self.clear_btn = ctk.CTkButton(
            quick_row, text="Clear All", height=34, corner_radius=8,
            fg_color="#4C0519", hover_color=ACCENT_RED_HOVER, text_color="#FDA4AF",
            font=("Segoe UI", 12, "bold"), command=self.clear_sentence
        )
        self.clear_btn.grid(row=0, column=2, padx=(5, 0), sticky="ew")

        # 3) PRIMARY ACTION BUTTONS
        self.btn_frame = ctk.CTkFrame(self.control_frame, fg_color="transparent")
        self.btn_frame.grid(row=2, column=0, sticky="ew")
        self.btn_frame.grid_columnconfigure((0, 1), weight=1)

        self.start_btn = ctk.CTkButton(
            self.btn_frame, text="▶  Start Camera", height=48, corner_radius=12,
            fg_color=ACCENT_BLUE, hover_color=ACCENT_BLUE_HOVER,
            font=("Segoe UI", 15, "bold"), command=self.toggle_camera
        )
        self.start_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self.speak_btn = ctk.CTkButton(
            self.btn_frame, text="🔊  Speak Sentence", height=48, corner_radius=12,
            fg_color=ACCENT_INDIGO, hover_color="#4F46E5",
            font=("Segoe UI", 15, "bold"), command=self.speak_sentence
        )
        self.speak_btn.grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def toggle_camera(self):
        if not self.is_running:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                print("Failed to open camera.")
                return
            self.is_running = True
            self.video_card.configure(border_color=ACCENT_BLUE)
            self.start_btn.configure(
                text="■  Stop Camera", fg_color=ACCENT_RED, hover_color=ACCENT_RED_HOVER
            )
            self.status_pill.configure(
                text="  ●  LIVE • 0 FPS  ", fg_color="#064E3B", text_color="#6EE7B7"
            )
            self.update_frame()
        else:
            self.is_running = False
            self.video_card.configure(border_color=BORDER_SUBTLE)
            self.start_btn.configure(
                text="▶  Start Camera", fg_color=ACCENT_BLUE, hover_color=ACCENT_BLUE_HOVER
            )
            self.status_pill.configure(
                text="  ●  STANDBY  ", fg_color=BG_INNER, text_color=TEXT_MUTED
            )
            if self.cap:
                self.cap.release()
            self.video_label.configure(
                image="",
                text="✋  Ready to Translate\n\nClick 'Start Camera' below to begin live sign recognition"
            )

    def update_frame(self):
        if not self.is_running:
            return

        success, image = self.cap.read()
        if success:
            curr_time = time.time()
            fps = 1 / (curr_time - self.prev_time) if self.prev_time > 0 else 0
            self.prev_time = curr_time
            self.status_pill.configure(text=f"  ●  LIVE • {int(fps)} FPS  ")

            image = cv2.flip(image, 1)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.hands.process(image_rgb)

            self.frames_since_last_action += 1

            if results.multi_hand_landmarks and results.multi_handedness:
                for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                    physical_hand = handedness.classification[0].label

                    draw_landmarks(image_rgb, hand_landmarks)
                    landmarks = extract_landmarks(hand_landmarks)

                    predicted_char, confidence = self.predictor.predict(landmarks)
                    commands = ["Space", "Delete", "Clear"]

                    if physical_hand == "Left" and predicted_char in commands:
                        confidence = 0.0
                        self.hand_status_label.configure(
                            text="Use Right Hand!", text_color="#FCA5A5", fg_color="#3F1D24"
                        )
                    elif physical_hand == "Right" and predicted_char not in commands:
                        confidence = 0.0
                        self.hand_status_label.configure(
                            text="Use Left Hand!", text_color="#FCA5A5", fg_color="#3F1D24"
                        )
                    else:
                        if physical_hand == "Right":
                            self.hand_status_label.configure(
                                text="Right Hand (Commands)", text_color="#6EE7B7", fg_color="#064E3B"
                            )
                        else:
                            self.hand_status_label.configure(
                                text="Left Hand (Letters)", text_color="#93C5FD", fg_color="#1E3A8A"
                            )

                    self.last_predicted_char = predicted_char
                    self.prediction_confidence = confidence

                    char_font_size = 48 if len(str(predicted_char)) == 1 else 24
                    self.pred_char_label.configure(
                        text=f"{predicted_char}",
                        font=("Segoe UI", char_font_size, "bold")
                    )
                    self.conf_progressbar.set(confidence)
                    self.conf_label.configure(text=f"{int(confidence * 100)}%")

                    if confidence >= 0.85:
                        self.conf_progressbar.configure(progress_color=ACCENT_GREEN)
                        self.char_badge.configure(border_color=ACCENT_GREEN)
                    elif confidence >= 0.5:
                        self.conf_progressbar.configure(progress_color=ACCENT_AMBER)
                        self.char_badge.configure(border_color=ACCENT_AMBER)
                    else:
                        self.conf_progressbar.configure(progress_color=ACCENT_RED)
                        self.char_badge.configure(border_color=BORDER_SUBTLE)

                    if self.typing_enabled and confidence > 0.85:
                        if predicted_char == self.current_pending_char:
                            self.pending_char_frames += 1
                        else:
                            self.current_pending_char = predicted_char
                            self.pending_char_frames = 1

                        hold_ratio = min(self.pending_char_frames / self.required_stable_frames, 1.0)
                        self.hold_progressbar.set(hold_ratio)
                        self.hold_label.configure(text=f"{self.pending_char_frames} / {self.required_stable_frames}")

                        if self.pending_char_frames >= self.required_stable_frames:
                            if predicted_char != self.last_added_char or self.frames_since_last_action > self.action_cooldown:
                                self.process_prediction(predicted_char)
                                self.last_added_char = predicted_char
                                self.frames_since_last_action = 0
                                self.pending_char_frames = 0
                                self._flash_until = time.time() + 0.45
                                self.hold_progressbar.set(1.0)
                                self.hold_label.configure(text=f"✓ ADDED {predicted_char}!", text_color="#34D399")
                    else:
                        self.pending_char_frames = 0
                        self.current_pending_char = ""
                        self.hold_progressbar.set(0)
                        if not self.typing_enabled:
                            self.hold_label.configure(text="PAUSED (Press P)", text_color=ACCENT_AMBER)
                        else:
                            self.hold_label.configure(text=f"0 / {self.required_stable_frames}", text_color=ACCENT_GREEN)

                    break
            else:
                self.pred_char_label.configure(text="—", font=("Segoe UI", 48, "bold"))
                self.char_badge.configure(border_color=BORDER_SUBTLE)
                self.hand_status_label.configure(
                    text="Waiting for Hand", text_color=TEXT_MUTED, fg_color=BG_INNER
                )
                self.conf_progressbar.set(0)
                self.conf_label.configure(text="0%")
                self.hold_progressbar.set(0)
                self.hold_label.configure(text=f"0 / {self.required_stable_frames}")
                self.pending_char_frames = 0
                self.current_pending_char = ""

            img = Image.fromarray(image_rgb)
            imgtk = ctk.CTkImage(light_image=img, dark_image=img, size=(640, 480))
            self.video_label.configure(image=imgtk, text="")
            self.video_label.image = imgtk

        self.after(15, self.update_frame)

    def toggle_typing(self):
        self.typing_enabled = not self.typing_enabled
        self.pending_char_frames = 0
        self.current_pending_char = ""
        self.hold_progressbar.set(0)
        if self.typing_enabled:
            self.typing_btn.configure(
                text="● Live Typing: ON (P)", fg_color="#064E3B", hover_color="#065F46", text_color="#6EE7B7"
            )
            self.hold_label.configure(text=f"0 / {self.required_stable_frames}", text_color=ACCENT_GREEN)
        else:
            self.typing_btn.configure(
                text="❚❚ Live Typing: OFF (P)", fg_color="#451A03", hover_color="#78350F", text_color="#FCD34D"
            )
            self.hold_label.configure(text="PAUSED (Press P)", text_color=ACCENT_AMBER)

    def process_prediction(self, char):
        if char == "Space":
            self.current_sentence += " "
        elif char == "Delete":
            self.current_sentence = self.current_sentence[:-1]
        elif char == "Clear":
            self.current_sentence = ""
        else:
            self.current_sentence += char

        self.update_sentence_ui()

    def update_sentence_ui(self):
        self.sentence_textbox.configure(state="normal")
        self.sentence_textbox.delete("0.0", "end")
        self.sentence_textbox.insert("0.0", self.current_sentence)
        self.sentence_textbox.configure(state="disabled")
        self._refresh_suggestions()

    def _refresh_suggestions(self):
        if not self.current_sentence or self.current_sentence.endswith(" "):
            matches = []
        else:
            prefix = self.current_sentence.split(" ")[-1].upper()
            matches = [w for w in COMMON_WORDS if w.startswith(prefix) and w != prefix][:3]
        self._current_suggestions = matches

        if not matches:
            self.suggest_frame.grid_remove()
            return

        self.suggest_frame.grid(row=2, column=0, padx=18, pady=(0, 8), sticky="ew")
        for i, btn in enumerate(self.suggest_buttons):
            if i < len(matches):
                btn.configure(text=matches[i])
                btn.pack(side="left", expand=True, fill="x", padx=3)
            else:
                btn.pack_forget()

    def apply_suggestion(self, idx):
        if idx >= len(getattr(self, "_current_suggestions", [])):
            return
        word = self._current_suggestions[idx]
        if not self.current_sentence or self.current_sentence.endswith(" "):
            self.current_sentence += word + " "
        else:
            parts = self.current_sentence.split(" ")
            parts[-1] = word
            self.current_sentence = " ".join(parts) + " "
        self.update_sentence_ui()

    def open_asl_guide(self):
        if self.guide_window is not None and self.guide_window.winfo_exists():
            self.guide_window.focus()
            return
        self.guide_window = ctk.CTkToplevel(self)
        self.guide_window.title("ASL Finger-Spelling Reference Guide")
        self.guide_window.geometry("720x540")
        self.guide_window.configure(fg_color=BG_APP)

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        guide_path = os.path.join(base_dir, "gesture_guide.jpg")
        if os.path.exists(guide_path):
            pil_img = Image.open(guide_path)
            w, h = pil_img.size
            scale = min(680 / w, 480 / h)
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(int(w * scale), int(h * scale)))
            lbl = ctk.CTkLabel(self.guide_window, image=ctk_img, text="")
            lbl.image = ctk_img
            lbl.pack(expand=True, padx=16, pady=16)
        else:
            ctk.CTkLabel(
                self.guide_window, text="gesture_guide.jpg not found.",
                font=("Segoe UI", 14), text_color=TEXT_MUTED
            ).pack(expand=True)

    def clear_sentence(self):
        self.current_sentence = ""
        self.update_sentence_ui()

    def speak_sentence(self):
        if self.current_sentence.strip():
            self.speech_engine.speak(self.current_sentence)

    def _animate_ui(self):
        """Smooth UI animations: pulsing live glow, lock flash, and speaking indicator."""
        self._anim_tick = (self._anim_tick + 1) % 24
        phase = self._anim_tick // 6  # 0..3 cycle

        # 1. Breathing welcome text & pulsing live camera border
        if self.is_running:
            live_borders = ["#0EA5E9", "#38BDF8", "#6366F1", "#38BDF8"]
            self.video_card.configure(border_color=live_borders[phase])
        else:
            idle_colors = ["#94A3B8", "#38BDF8", "#A5B4FC", "#38BDF8"]
            self.video_label.configure(text_color=idle_colors[phase])

        # 2. Flash highlight on Sign Tile when a letter is added
        if time.time() < self._flash_until:
            self.char_badge.configure(fg_color="#064E3B", border_color="#34D399")
            self.pred_char_label.configure(text_color="#6EE7B7")
        else:
            self.char_badge.configure(fg_color=BG_INNER)
            self.pred_char_label.configure(text_color="#38BDF8")

        # 3. Animated Speaking button indicator
        if self.speech_engine.is_speaking:
            dots = "." * ((phase % 3) + 1)
            self.speak_btn.configure(
                text=f"🔊  Speaking{dots}", fg_color=ACCENT_GREEN, hover_color=ACCENT_GREEN_HOVER
            )
        else:
            self.speak_btn.configure(
                text="🔊  Speak Sentence", fg_color=ACCENT_INDIGO, hover_color="#4F46E5"
            )

        self.after(140, self._animate_ui)

    def on_closing(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
        self.destroy()
