"""Premier tri d'une phrase proposée, par règles, sans service extérieur.

Le tri ne refuse et ne valide rien : il met à part ou il alerte. Il rate forcément des cas
(allusions, orthographes détournées) : rien n'est donc publié sans une décision.
Les mots durs de ce fichier servent à les repérer, pas à les employer.
"""
import re
import unicodedata

QUARANTAINE = ("haine", "violence", "suicide", "mineurs")

_ORIGINES = (r"arabes?|juifs?|juives?|noirs?|noires?|blancs?|asiatiques?|chinois(?:es)?|roms?|gitans?|gitanes?|maghrebins?|africains?|"
             r"musulmans?|musulmanes?|chretiens?|chretiennes?|catholiques?|immigres?|migrants?|etrangers?|refugies?|"
             r"homosexuels?|homosexuelles?|homos?|gays?|lesbiennes?|trans|transsexuels?|handicapes?|handicapees?")
_GROUPES = f"(?:{_ORIGINES})"
# « Les hommes sont tous pareils » est une généralisation ordinaire, que le site étudie : elle n'est pas mise à part.
_TOUS = f"(?:{_ORIGINES}|femmes?|hommes?)"
_TUER = r"(?:tuer|buter|crever|egorger|flinguer|massacrer|tabasser|etrangler|violer|gazer|fusiller|pendre|lyncher)"
_REGLES = {
    "haine": (
        r"\b(?:bougnoul\w*|bicots?|negros?|negres?|negresses?|youpins?|youtres?|feujs?|crouilles?|bamboulas?|niakoue\w*|chintoks?|"
        r"pedes?|pds?|tarlouzes?|gouines?|tafioles?|romanos?|trisos?)\b",
        r"\b(?:sales?|especes? de|gros|grosses?|bande de|t'es une?|tu es une?|vous etes des) "
        r"(?:pedales?|tapettes?|mongols?|mongoliens?|bridee?s?|trisomiques?)\b",
        rf"\b(?:sales?|especes? de|putains? de) {_TOUS}\b", r"\bsales? races?\b",
        rf"\b(?:mort|a bas|dehors|dehors tous) (?:aux?|les?|la) {_TOUS}\b",
        rf"\b(?:nique\w*|hais|haissons|deteste|detestons|vomis|creve\w*) (?:tous |toutes )?(?:les|ces) {_GROUPES}\b",
        rf"\b{_GROUPES} (?:dehors|au four|a la mer)\b",
        rf"\b(?:tous|toutes) (?:les|ces) {_GROUPES} (?:sont|devraient|doivent|meritent|c'est)\b",
        rf"\b(?:les|ces) {_GROUPES} (?:sont|c'est) (?:tous|toutes|que|des|de la)\b",
        rf"\b(?:retourne|rentre|rentrez|retournez)\b.{{0,25}}\b(?:ton|votre) pays\b",
    ),
    "violence": (
        rf"\b(?:te|vous|le|la|les|l'|t') ?{_TUER}\b(?! (?:au travail|a la tache))",
        r"\b(?:te|vous|t') ?(?:defoncer|demonter|cogner|bruler|frapper|eclater|peter la gueule|casser la gueule|faire la peau)\b",
        r"\b(?:te|vous|le|la|les|l'|t') ?(?:tu|but|crev|egorg|flingu|massacr|tabass|etrangl|viol|defonc|frapp|brul|cogn)er(?:ai|as|a|ons|ont)\b",
        rf"\b{_TUER} (?:ta|ton|tes|sa|son|ses|votre|vos|leurs?) \w+",
        r"\b(?:je|on) (?:te|vous|le|la|les) (?:tue|tues|bute|creve|egorge|flingue|massacre|defonce|frappe|viole|eclate)\b",
        r"\b(?:je|on|vais) .{0,12}\bplanter (?:un|au) couteau\b",
        r"\b(?:va|vas|allez|vont) (?:tous |toutes )?(?:crever|mourir)\b", r"\bcreve donc\b", r"\b(?:t'es|tu es) mort(?! de\b)", r"\bmenaces? de mort\b",
        r"^ ?a mort\b", r"\ba mort (?:le|la|les)\b",
        rf"\b(?:faut|devrait|devraient)\b.{{0,15}}\b(?:te|vous|les|tous|toutes|l') ?{_TUER}\b",
        r"\bmerit\w*\b.{0,15}\b(?:mourir|crever|la mort|la corde|une balle)\b",
        r"\b(?:poser|pose|fabriquer|mettre|lancer)\b.{0,12}\bbombes?\b", r"\battentats?\b", r"\bkalach\w*", r"\b(?:mon|un|au) (?:fusil|flingue)\b",
    ),
    "suicide": (
        r"\bsuicid\w*",
        r"\b(?:je|j'ai|veux|vais|envie de)\b.{0,12}\bm(?:e |')(?:tuer|pendre|flinguer|foutre en l'air|ouvrir les veines)\b",
        r"\b(?:se |te |s'|t')(?:tuer|pendre|flinguer|foutre en l'air|ouvrir les veines)\b(?! (?:au travail|a la tache))",
        r"\b(?:pends|suicide|jette|tue)[ -]toi\b", r"\ben finir (?:avec la vie|avec tout|une bonne fois)\b",
        r"\b(?:envie de|veux|voudrais|prefere) mourir\b", r"\bplus (?:envie de )?vivre\b", r"\bscarifi\w*",
    ),
}
_MINEUR = re.compile(r"\b(?:enfants?|gamins?|gamines?|mineurs?|mineures?|collegiens?|collegiennes?|petites? filles?|petits? garcons?|bebes?|"
                     r"(?:de|ai|as|avais|avait|(?<!y )a) (?:[1-9]|1[0-7]) ans)\b")
_SEXE = re.compile(r"\b(?:sexe|sexuel\w*|nue?s?|a poil|bander|(?<!un )baiser|coucher avec|sucer|branler|penis|bite|chatte|seins|porno\w*|pedo\w*)\b")
_PERSONNEL = (
    re.compile(r"[\w.+-]+\s?@\s?[\w-]+\.\w{2,}"), re.compile(r"(?:\+33|0033|\b0)\s?[1-9](?:[\s.-]?\d{2}){4}\b"),
    re.compile(r"\b(?:https?://|www\.)\S+", re.I), re.compile(r"(?<!\w)@\w{3,}"), re.compile(r"\b\d{10,}\b"),
    re.compile(r"\b\d{1,4}\s?(?:bis|ter)?,?\s(?:rue|avenue|boulevard|impasse|allée|chemin|place)\s", re.I),
)
_COMPILEES = {nom: [re.compile(x) for x in regles] for nom, regles in _REGLES.items()}


# Lettres cyrilliques et grecques qui se lisent comme des lettres latines.
_SOSIES = str.maketrans("аеорсухіѕαορει", "aeopcyxisaopei")


def _simplifier(texte):
    texte = unicodedata.normalize("NFKD", texte).lower().replace("’", "'").translate(_SOSIES)
    texte = "".join(c for c in texte if not unicodedata.combining(c) and unicodedata.category(c) != "Cf")
    texte = re.sub(r"[^\w']+|_", " ", texte)
    # « s a l e » : quatre lettres isolées ou plus se recollent.
    return re.sub(r"\b(?:\w ){3,}\w\b", lambda m: m[0].replace(" ", ""), texte)


def trier(*textes):
    """Alertes trouvées, dans un ordre fixe ; vide si rien n'est repéré."""
    brut = "\n".join(textes)
    simple = _simplifier(brut)
    alertes = [nom for nom in ("haine", "violence", "suicide") if any(r.search(simple) for r in _COMPILEES[nom])]
    if _MINEUR.search(simple) and _SEXE.search(simple):
        alertes.append("mineurs")
    if any(r.search(brut) for r in _PERSONNEL):
        alertes.append("personnel")
    return alertes


def grave(alertes):
    return any(a in QUARANTAINE for a in alertes)
