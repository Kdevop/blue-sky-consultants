LANG_MAP = {
    # England / Common
    "en": "English",
    # Africa
    "aa": "Afar", "ak": "Akan", "am": "Amharic", "ar": "Arabic", "bm": "Bambara",
    "ee": "Ewe", "ff": "Fulah", "ha": "Hausa", "ig": "Igbo", "kg": "Kongo",
    "ki": "Kikuyu", "kr": "Kanuri", "lg": "Ganda", "ln": "Lingala", "lu": "Luba-Katanga",
    "mg": "Malagasy", "na": "Nauru", "nd": "North Ndebele", "ng": "Ndonga", "nr": "South Ndebele",
    "om": "Oromo", "rn": "Kirundi", "rw": "Kinyarwanda", "sg": "Sango", "sn": "Shona",
    "so": "Somali", "ss": "Swati", "st": "Southern Sotho", "sw": "Swahili", "ti": "Tigrinya",
    "tn": "Tswana", "ts": "Tsonga", "ve": "Venda", "wo": "Wolof", "xh": "Xhosa",
    "yo": "Yoruba", "zu": "Zulu",
    # Europe (excl. Eng)
    "be": "Belarusian", "bg": "Bulgarian", "br": "Breton", "bs": "Bosnian", "ca": "Catalan",
    "co": "Corsican", "cs": "Czech", "cy": "Welsh", "da": "Danish", "de": "German",
    "el": "Greek", "es": "Spanish", "et": "Estonian", "eu": "Basque", "fi": "Finnish",
    "fo": "Faroese", "fr": "French", "fy": "Western Frisian", "ga": "Irish", "gd": "Scottish Gaelic",
    "gl": "Galician", "hr": "Croatian", "hu": "Hungarian", "is": "Icelandic", "it": "Italian",
    "lb": "Luxembourgish", "li": "Limburgish", "lt": "Lithuanian", "lv": "Latvian", "mk": "Macedonian",
    "mo": "Moldavian", "mt": "Maltese", "nb": "Norwegian Bokmål", "nl": "Dutch", "nn": "Norwegian Nynorsk",
    "no": "Norwegian", "oc": "Occitan", "pl": "Polish", "pt": "Portuguese", "rm": "Romansh",
    "ro": "Romanian", "ru": "Russian", "sc": "Sardinian", "se": "Northern Sami", "sh": "Serbo-Croatian",
    "sk": "Slovak", "sl": "Slovenian", "sq": "Albanian", "sr": "Serbian", "sv": "Swedish",
    "uk": "Ukrainian", "vo": "Volapük",
    # Asia
    "ae": "Avestan", "as": "Assamese", "az": "Azerbaijani", "bn": "Bengali", "bo": "Tibetan",
    "cn": "Cantonese", "dv": "Divehi", "dz": "Dzongkha", "fa": "Persian", "gu": "Gujarati",
    "he": "Hebrew", "hi": "Hindi", "hy": "Armenian", "id": "Indonesian", "ja": "Japanese",
    "jv": "Javanese", "ka": "Georgian", "kk": "Kazakh", "km": "Central Khmer", "kn": "Kannada",
    "ko": "Korean", "ks": "Kashmiri", "ku": "Kurdish", "ky": "Kirghiz", "lo": "Lao",
    "ml": "Malayalam", "mn": "Mongolian", "mr": "Marathi", "ms": "Malay", "my": "Burmese",
    "ne": "Nepali", "or": "Oriya", "pa": "Punjabi", "ps": "Pashto", "sa": "Sanskrit",
    "sd": "Sindhi", "si": "Sinhala", "ta": "Tamil", "te": "Telugu", "tg": "Tajik",
    "th": "Thai", "tk": "Turkmen", "ug": "Uighur", "ur": "Urdu", "uz": "Uzbek",
    "yi": "Yiddish", "zh": "Chinese",
    # North America
    "cr": "Cree", "iu": "Inuktitut", "ik": "Inupiaq", "nv": "Navajo", "oj": "Ojibwa",
    # South America
    "ay": "Aymara", "gn": "Guarani", "qu": "Quechua",
    # Australia
    "bi": "Bislama", "ch": "Chamorro", "fj": "Fijian", "ho": "Hiri Motu", "mh": "Marshallese",
    "mi": "Maori", "sm": "Samoan", "to": "Tongan", "ty": "Tahitian",
    # Constructed / Other
    "eo": "Esperanto", "ia": "Interlingua", "ie": "Interlingue", "io": "Ido",
    "la": "Latin", "pi": "Pali", "cu": "Church Slavic", "xx": "No Language"
}

language_bins = {
    "England": ["en"],
    "Africa": ["aa","ak","am","ar","bm","ee","ff","ha","ig","kg","ki","kr","lg","ln","lu","mg","na","nd","ng","nr","om","rn","rw","sg","sn","so","ss","st","sw","ti","tn","ts","ve","wo","xh","yo","zu"],
    "Europe (excl. Eng)": ["be","bg","br","bs","ca","co","cs","cy","da","de","el","es", "et","eu","fi","fo","fr","fy","ga","gd","gl","hr","hu","is","it","lb","li","lt","lv","mk","mo","mt","nb","nl","nn","no","oc","pl","pt","rm","ro","ru","sc","se","sh","sk","sl","sq","sr","sv","uk","vo"],
    "Asia": ["ae","as","az","bn","bo","cn","dv","dz","fa","gu","he","hi","hy","id","ja","jv","ka","kk","km","kn","ko","ks","ku","ky","lo","ml","mn","mr","ms","my","ne","or","pa","ps","sa","sd","si","ta","te","tg","th","tk","ug","ur","uz","yi","zh"],
    "North America": ["cr","iu","ik","nv","oj"],
    "South America": ["ay","gn","qu", "es"],
    "Australia": ["bi","ch","fj","ho","mh","mi","sm","to","ty","na"],
    "Constructed / Other": ["eo","ia","ie","io","la","pi","cu","xx"]
}

def get_lang_name(code):
    """Returns the full language name or the code if not found."""
    if not isinstance(code, str):
        return "Unknown"
    return LANG_MAP.get(code.lower().strip(), code)

def get_continent(lang):
    for continent, langs in language_bins.items():
        if lang in langs:
            return continent
    return "Constructed / Other"