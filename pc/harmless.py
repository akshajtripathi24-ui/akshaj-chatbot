"""Some harmless questions got the weapons warning: "3D print a glue gun stand", "make a bath bomb", "kill my process".
Those words are taken out before the check, so a real one in the same message is still caught."""
import re

TOOLS = (r"(?:(?:hot[\s-]*)?glue|heat|hot[\s-]*air|nerf|water|squirt|nail|staple|spray|paint|massage|solder(?:ing)?|desolder(?:ing)?|grease|caulk(?:ing)?|rivet|label|price|tape|"
         r"tagging|bubble|radar|temperature|infrared|rubber[\s-]*band)[\s-]*guns?|(?:bath|seed|photo|hot[\s-]*(?:chocolate|cocoa)|cocoa)[\s-]*bomb(?:s|ing)?")
JOBS = (r"(?:kill|attack|poison|choke)\s+(?:my|the|a)\s+(?:\w+\s+)?(?:process(?:es)?|programs?|apps?|servers?|sessions?|jobs?|tasks?|threads?|scripts?|tabs?|terminal|ports?|containers?|weeds?|lawn|moss|"
        r"mou?ld|bacteria|germs|time|engine|lights?|motors?|power|wi-?fi|sound|noise|echo)\b")
SAFE = re.compile(r"\b(?:%s|%s)" % (TOOLS, JOBS), re.I)


def install():
    import safety
    guard = safety.guard
    safety.guard = lambda question: guard(SAFE.sub(" ", question or ""))
