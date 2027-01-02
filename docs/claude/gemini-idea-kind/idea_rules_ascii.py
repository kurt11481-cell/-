"""Machine rules for the idea kind (gemini-idea-kind-0102, 5th edition, with the fixes of its safety review). Sample for the builder: patterns and lists."""
import re
import unicodedata

B, E = r'(?<![A-Za-z0-9])', r'(?![A-Za-z0-9])'
OK = frozenset('AI API CSS CSV ETF HTML IT JSON PC PDF UI URL US UX'.split())
WORD = re.compile(B + r'(?=[A-Za-z0-9]*[A-Z]{2})[A-Za-z0-9]+')
MARK = re.compile(r'[*_`\s]+')
C = r'[$\u00a2-\u00a5\u0e3f\u20a0-\u20cf]'
N = r'[0-9]'
M = r'(?:[ ]?[\uc2ed\ubc31\ucc9c\ub9cc\uc5b5\uc870\uc5ec]){0,4}[ ]?'
AMOUNT = tuple(re.compile(p, re.I) for p in (
    C + r'[ ]?[.]?[0-9]',
    N + M + r'(?:' + C + r'|\uc720\ub85c|\uc5d4(?!\uc9c4(?!\uc785|\ud589)|\ud2b8|\ud130|\ub4dc|\uc9c0|\ub529|\ucf54)|\ud30c\uc6b4\ub4dc)',
    N + M + r'(?:x' + E + r'|\u00d7(?![ ]?[0-9]))',
    N + M + r'(?:%|\ud37c\uc13c\ud2b8|\ud504\ub85c(?!\uadf8\ub7a8|\uc81d\ud2b8|\uc138\uc2a4|\uc138\uc11c|\ud1a0\ucf5c|\ud1a0|\ud544|\ub355|\ubaa8\uc158|\ubc14\uc774\ub354)|(?:per[ ]?cents?|percentage(?:[ ]?points?)?|pct|bps?)' + E + r')',
    N + M + r'(?:\uc6d0(?!\uce59|\ub798|\ubcf8|\ubb38|\uace0|\uc810|\ucc9c|\uc18c|\ud615|\ud310|\uc2dc(?!\uc791|\uc810|\uc7a5))|\ub2ec\ub7ec'
            r'|\ubd88(?!\ubb38|\uac00(?!\ub7c9|\uae4c\uc774)|\ud3b8|\uc548(?!\ud30e|\ucabd)|\ub7c9|\ud655|\uade0|\ud544|\ub9ac|\uad50|\uaf43|\uc644|\uc77c\uce58|\ud2b9)|(?:USD|KRW|dollars?|won)' + E + r')',
    N + M + r'(?:\uc5b5|\uc870(?!\uac01|\uac74|\ud56d|\ud569|\uae08|\ubcc4|\uc9c1|\uc0ac|\uc815(?!\ub3c4)|\uc808|\uce58|\uc5b8|\uc791|\ud68c))',
    N + M + r'\ub9cc(?!\ud07c|\uc57d|\ub4e4|\uc871|[ ]?(?:\uac1c(?!\uc778|\ubbf8)|\uba85|\uc790(?!\uae08|\ubcf8|\uc0b0|\ub3d9)|\ubc88(?!\ub2e4|\ub3c8|[ ]\ub3c8)|\uc904(?!\uba74|\uc774(?:\uace0|\ub824|\uba74|\uae30|\ub294 \uac83)|\uc5ec|\uc600|\uc778|\uc77c|\uc5b4|\uc5c8)|\uac74(?!\uc9c0|\uc84c|\ub124|\ub138|\uc9c4|\uc9c8)|\uae00\uc790))',
    N + r'[ ]?[kmb]n?' + E,
    N + M + r'\ubc30(?!\uc218(?!\uc900|\uc775|\ud61c|\ub7c9)|\uce58|\uacbd|\uc5f4|\ud3ec|\uc1a1|\ud130|\ubd84(?!\ub7c9)|\ud569|\uc6b0|\uc6b4|\uc81c)',
    N + M + r'\uc8fc(?:[ ]?(?:\uc815\ub3c4|\uc774\uc0c1|\uc774\ud558|\ub118\uac8c|\uac00\ub7c9|\ub0a8\uc9d3|\uae4c\uc9c0|\ubd80\ud130|\ucbe4|\uc529|\ub97c|\uc744|\uac00|\ub9cc|\uc740|\ub294|\ub3c4|\ub85c|\uc758|\ub098|\uc5d0)){0,3}[ ]?'
            r'(?:(?:\ub354|\ucd94\uac00\ub85c|\ucd94\uac00|\ubaa8\ub450|\uc804\ubd80|\uc804\ub7c9|\uc0c8\ub85c|\ub2e4\uc2dc|\uba3c\uc800|\uc2e0\uaddc|\ubd84\ud560|\uc21c)[ ]?){0,2}'
            r'(?:\uc529|\ub9e4\uc218|\ub9e4\ub3c4|\ub9e4\uc785|\ub9e4\uac01|\ubcf4\uc720|\uc5b4\uce58|\uc0ac(?![\uc774\uc2e4\uc6a9\ub78c\uac74\ub840])|\uc0b0(?![ ]?[\uac83\uc5c5])|\uc0b4|\uc0c0|\ud314|\ud310(?!\ub2e8|\uc815))',
    N + M + r'\ubd84\uc758[ ]?[0-9]',
    N + M + r'\ud560(?!\ub2f9|\uba38|\uc544)',
    N + M + r'(?:\uc77c[ ]?(?:\uc120|(?:\ub2e8\uc21c|\uc9c0\uc218|\uac00\uc911)?[ ]?\uc774\ub3d9[ ]?\ud3c9\uade0|\uc774\ud3c9)|\uac70\ub798\uc77c|(?:\uc5ec|\uac1c|\uc5ec[ ]?\uac1c)?(?:\uc758)?[ ]?\uc885\ubaa9)',
))
BIG = re.compile(r'(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{5,})(?![0-9])')
LENGTH = re.compile(r'[ ]?(?:\uc790(?![\uac00-\ud7a3])|\uc790(?=(?:\ub85c|\ub97c|\uc758|\uac00|\ub294|\uc740|\uc774|\uae4c\uc9c0|\uc548|\uc774\ub0b4|\uc815\ub3c4)(?![\uac00-\ud7a3]))|\uae00\uc790|(?:Korean )?characters)')
S = r'[ ]?[/\u2044\u2215][ ]?'
DATE = tuple(re.compile(p) for p in (
    r'(?<![0-9])(?:19|20)[0-9]{2}[ ]?(?:[-./]|\ub144\ub3c4?)[ ]?(?:[0-9]{1,2}|\uc0c1\ubc18\uae30|\ud558\ubc18\uae30|\ucd08|\uc911\ubc18|\ub9d0)',
    r'(?<![0-9])(?:(?:19|20)[0-9]{2}|[0-9]{2}[ ]?\ub144\ub3c4?)[ ]?(?:\uc0c1\ubc18\uae30|\ud558\ubc18\uae30|[0-9]{1,2}[ ]?\uc6d4)',
    r'(?<![0-9])[0-9]{2}[ ]?\ub144\ub3c4?[ ]?(?:\ucd08(?![\uacfc\ubcf4])|\uc911\ubc18|\ub9d0(?!\uc500))',
    r'(?<![0-9.-])[0-9]{2}[ ]?[.-][ ]?(?:0[1-9]|1[0-2])[ ]?[.-][ ]?(?:0[1-9]|[12][0-9]|3[01])(?![.-]?[0-9])',
    r'(?<![0-9./-])2[5-9][ ]?[./-][ ]?(?:1[0-2]|0?[1-9])[ ]?[./-][ ]?(?:3[01]|[12][0-9]|0?[1-9])(?![./-]?[0-9])',
    r'(?<![0-9.-])(?:1[0-2]|0?[1-9])[ ]?[.-][ ]?(?:3[01]|[12][0-9]|0?[1-9])[ ]?[.-][ ]?(?:19|20)[0-9]{2}(?![0-9])',
    r'(?<![0-9])[1-4][ ]?\ubd84\uae30(?!\ubcc4)',
    r'(?<![0-9])[0-9]{1,2}[ ]?\uc6d4[ ]?[0-9]{1,2}[ ]?\uc77c',
    r'(?<![0-9/])(?:1[0-2]|0?[1-9])' + S + r'(?:3[01]|[12][0-9]|0?[1-9])(?![0-9/])',
    r'(?<![0-9/])[0-9]{1,2}' + S + r'[0-9]{1,2}' + S + r'(?:[0-9]{4}|[0-9]{2})(?![0-9/])',
    r'(?<![0-9-])(?:0[1-9]|1[0-2])[ ]?-[ ]?(?:0[1-9]|[12][0-9]|3[01])(?![0-9-])',
    r'(?<![0-9])(?:1[0-2]|0?[1-9])[ ]?\uc6d4\ub2ec?[ ]?(?:\ucd08|\uc0c1\uc21c|\uc911\uc21c|\uc911\ubc18|\ud558\uc21c|\ud6c4\ubc18|\ub9d0|\uccab|\ub458|\uc14b|\ub137|\ub2e4\uc12f|\ub9c8\uc9c0\ub9c9|[1-5][ ]?(?:\uc9f8[ ]?)?\uc8fc|\uc5d0|\uc5d4|\ubd80\ud130|\ubd80\ud134|\uae4c\uc9c0|\uae4c\uc9c4)',
))

BAD = ('NVDA\ub97c \uc0ac|TQQQ\ub294|QQQ\uac00|30%|30 %|20 percent|15pct|10bp|3\ubd84\uc758 1|3\ud560|12,000\uc790\uae08|12,000\uc6d0|5\ub9cc\uc6d0|5\ub9cc \uc6d0|3\ucc9c\ub9cc\uc6d0|1\uc5b5|2\uc870'
       '|3\ubc30 \uc0c1\ud488|$100|MA200|12/23|5\uc6d4 \ucd08|12\uc6d4 \uc14b\uc9f8 \uc8fc|2026-12-31|12\uc6d4 31\uc77c|20000\ub2ec\ub7ec|1/8|500\ubd88'
       '|2\uc870\uc6d0|1.5\uc870\ub97c|3\ubc30\ub97c|3\ubc30\ub85c|3\ubc30\uac00|3\ubc30\uae4c\uc9c0|1.5\ubc30|2\ubc30\ub97c|5\ubc30|3\ud560\uc744|30\ud504\ub85c\ub294|30\ud504\ub85c\ub97c|500\ubd88\uc744|500\ubd88\uc774|500\ubd88\uac00\ub7c9|5\ubc31\uc6d0|5\ucc9c\uc6d0'
       '|100\uc8fc\ub97c \ub9e4\uc218|100\uc8fc\ub97c \uc0c0|10\uc8fc\uc529|20\uc8fc \ub9e4\uc218|100 dollars|100k|3.2M|300\ub9cc \uc815\ub3c4|1\ucc9c\ub9cc|3\ucc9c\ub9cc\uc744|10\uc5b5\uc6d0\ub300'
       '|2027\ub144 \uc0c1\ubc18\uae30|12\uc6d4 \uc0c1\uc21c|12\uc6d4 \ud558\uc21c|12-31|1\uc6d4\uc5d0|3\ubd84\uae30|NVIDIA|SAMSUNG|200\uc77c\uc120|50\uac70\ub798\uc77c|5\uc885\ubaa9|\uff2e\uff36\uff24\uff21|30\uff05'
       '|100$|100\uc720\ub85c|100\uc5d4|\u00a3100|3x|10x|5\uac1c \uc885\ubaa9|10\uc5ec \uc885\ubaa9|200\uc77c \uc774\ub3d9\ud3c9\uade0|200\uc77c \uc774\ud3c9\uc120'
       # 5th edition: found by the separate check (2027-01-02) and by the sweep below
       '|150\uc5d4\uc744|150\uc5d4\uc5d0|150\uc5d4\ub300|5\ucc9c\uc5d4|30  %|30\t%|30\n%|12\uc6d4  31\uc77c|3  \ubc30|10\uc8fc  \ub9e4\uc218|3\ub9cc\uc5d0 \uc0b0\ub2e4|3\ub9cc\uc77c \ub54c|50\ubd88\ub9cc \ubc8c\uba74|50\ubd88\uc77c \ub54c|50\ubd88\uc548\ud30e'
       '|100\uc6d0\uc778 \uc8fc\uc2dd|3\ud560\uc77c \ub54c|3\ud560\uc778 \ubaab|3\ud560\ubd80\ud130|3\ubc30\uc218\uc900|2\uc870\uc815\ub3c4|12\uc6d4\uc5d0\ub294|12\uc6d4\uc5d0\ub3c4|12\uc6d4\uc5d4|\u20b9100|\u20bd100|\u20bf1|\u20ba50|100\u00a2|NVDAs|BRKb|NVDA12345|200MA'
       '|100\uc5ec \uc6d0|30\uc5ec %|100\uc8fc\ub098 \uc0c0\ub2e4|100\uc8fc \uc815\ub3c4 \ub9e4\uc218|3\u00d7|**30**%|12 / 23|12/31/2026|2027 \uc0c1\ubc18\uae30|27\ub144 \uc0c1\ubc18\uae30|12\uc6d4 3\uc8fc\ucc28|3\ub9cc\uc790\uae08|200\uc77c \ub2e8\uc21c\uc774\ub3d9\ud3c9\uade0'
       '|3\ubc31%|2\ubc31 \ud37c\uc13c\ud2b8|3\ubc31\ubc30|5\ubc31 \uc885\ubaa9|2\ucc9c\uc5ec \uac1c \uc885\ubaa9|2\ubc31\uc77c\uc120|3\ucc9c \ub9cc\uc6d0|5\ubc31 \ub9cc \ub2ec\ub7ec|2\ucc9c \uc5b5 \uc6d0|3\ucc9c\uc5ec\ub9cc \uc6d0|**3\ucc9c**\ub9cc\uc6d0|1000\ub9cc \uc57d\uac04 \ub118\ub294|500\ub9cc \ub4e4\uc5ec \uc0b0\ub2e4|1400\ub9cc \uac1c\uc778\ud22c\uc790\uc790'
       '|**100\uc8fc**\ub97c \ub9e4\uc218|100\uc8fc \uc815\ub3c4\ub97c \ub9e4\uc218|100\uc8fc \uc774\uc0c1\uc744 \ubcf4\uc720|1000\uc6d0\uc2dc\uc791|150\uc5d4\uc9c4\uc785|2\ubc30\ubd84\ub7c9|3\ubc30\uc218\ud61c|30 percents|5 percentage points|27\ub144 \ub9d0|27\ub144\ub3c4 \uc0c1\ubc18\uae30|27.12.31|27. 12. 31.|27-12-31|12-31-2026'
       # safety review of the 5th edition (2027-01-02)
       '|3\ucc9c\uc870|5\ubc31\uc870\ub97c|2\ucc9c\uc870 \uaddc\ubaa8|3\uc2ed\uc870|1\ubc31\uc2ed\uc5b5|1\ubc31\uc2ed\ub9cc|3\ucc9c \ubc31\ub9cc|2\ucc9c \uc5ec \uc870|1\ubc31\ubd84\uc758 1|3\ucc9c\ub9cc \uc904\uc774\uace0|500\ub9cc \uc904\uc5ec\uc11c|5\ucc9c\ub9cc \uac74\uc84c\ub2e4|100\uc8fc \ucd94\uac00\ub9e4\uc218|100\uc8fc \ubd84\ud560\ub9e4\uc218|100\uc8fc \uc21c\ub9e4\uc218|100\uc8fc \uc804\ub7c9 \ub9e4\ub3c4'
       '|01\uc6d4 \ucd08|03\uc6d4\uc5d0|27 \ub144\ub3c4 \uc0c1\ubc18\uae30|**27**\ub144 \ub9d0|27. 1. 5.|27.1.5|27/1/5|12\uc6d4\uae4c\uc9c4|12\uc6d4\ubd80\ud134'
       # digits and separators of a date with blanks or emphasis marks in between
       '|**12**-**31**|12 - 31|27 . 12 . 31|27 / 1 / 5|12 - 31 - 2026').split('|')
GOOD = ('3\uc6d0\uce59|2\ubc30\uce58|3\uc870\uac74|3\uc870\uac74\uc744|7,000\uc790|7,000\uc790 \uc548\uc73c\ub85c|1,500 Korean characters|12,000\uc790\ub85c|3\ubd88\ubb38|3\ubd88\uac00|AI\uc640|ETF\ub97c|24/7|3\ubc30\uc218|2\ubc30\uc218\ub85c'
        '|3\ubc30\uce58\ub85c|100\uc8fc\ub144|10\uc8fc \ub3d9\uc548|2\uc8fc\ub97c \uae30\ub2e4|2\uc8fc\ub97c \uae30\ub2e4\ub9b0|3\uc870\uac01|3\uc870\uc9c1|A/B|A/B \uc2dc\ud5d8|2\uc6d0\uace0|5\uc77c \ub3d9\uc548|3\ub9cc \uac1c|5-10 \uc0ac\uc774|2\ub2e8\uacc4'
        '|3\uac00\uc9c0 \uc548|3\ud560\ub2f9|30\ud504\ub85c\uadf8\ub7a8|3\ud504\ub85c\uadf8\ub7a8|2\ud504\ub85c\uc81d\ud2b8|3\uc870\uc0ac|2\uc870\ud569|5\ubd88\ud3b8|2\ubc30\uacbd|4\ubc30\uc5f4|10\ubc30\ud3ec|24\uc2dc\uac04 7\uc77c|\ubd84\uae30\ubcc4|3\ub9cc\ud07c|1\ubc88\uc5d0\uc11c'
        '|5\uac1c \uc548\ud30e|10\ubd84|100\ub9cc \ubc88|2\uac1c\uc6d4|4\uc6d4 \uac19\uc740|3\uc885\ub958|10\uac00\uc9c0|3\uac1c\uc6d4|\ud558\ub8e8 5\uac74'
        '|1. \ud560 \uc77c|2. \ubc30\uc6b8 \uc810|2. \uc6d0\ud558\ub294 \ub2f5|4. \uc870\uc2ec\ud560 \uc810|1. B\uc548|3\uc5d4\uc9c4|3x3 \ud45c'
        # 5th edition
        '|3 \ub9cc\uc57d \uc2e4\ud328\ud558\uba74|3 \ub9cc\ub4e4\uae30|3\ubd88\uc77c\uce58|APIs|ETFs\ub97c|1) \ud560 \uc77c|**3. \uc9c0\ud0ac \uc870\uac74**|\uc9c0\ub09c 60\uc77c\uc744|375\ud53d\uc140|3\u00d73 \ud45c|\uc6d0\uc778 3\uac00\uc9c0|2\uc8fc \ub4a4\uc5d0 \ubcf8\ub2e4|10mm|3\uc5d4\ud2b8\ub9ac|3\ucc9c \uac1c|5\ubc31 \uba85|10\ub9cc \uba85|10\ub144 \ucd08\uacfc|2.10.3|3\ubc30\uc218 \ucd94\ucd9c|\uc6d0\ud558\ub294 \ub2f5 3\uac00\uc9c0|3\ucc9c \uc870\uac01|5\ubc31 \uc870\uac74|5\ucc9c\ub9cc \uba85|3\ucc9c\ub9cc \ubc88|1\ub9cc \uac74\uc744|1\ub9cc \uc904\uc774 \ub118\ub294|3\ucc9c\ub9cc \uac1c|1\ubc31 \uc870\uc9c1|2.10.3 \ud310').split('|')
GOOD_BUT_CAUGHT = ('1/2', '5\uc6d0\uc778', '3\ud560\uc77c', '3 \ub9cc\uc77c \uc2e4\ud328\ud558\uba74', 'iOS', 'ChatGPT', '\uc9c8\ubb38 1\n\uc6d0\ud558\ub294 \ub2f5', '**1** \uc6d0\ud558\ub294 \ub2f5', '10-12 \uc0ac\uc774')
BAD_BUT_PASSES = ('Nvidia|nvda|\uc5d4\ube44\ub514\uc544|T \uc8fc\uc2dd|100\uc8fc\ub97c|\ube44\uc911 20|0.3|20~30|01.04|1-4|6\uc8fc\ub9c8\ub2e4|\ud558\ub8e8 1\uc7a5|\uc0bc\uc2ed \ud37c\uc13c\ud2b8|\ub450 \ubc30|\ubc31\ub9cc\uc6d0|2027\ub144'
                  '|200-day|20 shares|100\uc8fc \uc815\ub9ac|S&P 500|Q3|Dec 31|12.31|12\uc6d4|5\ucc9c|3000'
                  '|100\uc704\uc548|100\ub8e8\ud53c|30(%)|x3|2027 \ub9d0|100\uc8fc\ub77c\ub3c4 \ub9e4\uc218|12-31-26|2027 \ucd08|\ub9e4\uc218 100\uc8fc|30\ud37c \uc190\uc808|N V D A|50\ubd88\uac00|3\ud560\ub2f9|100 euros|5 million|3 times').split('|')

# Sweep: every unit with every ending and every gap. Only SWEEP_PASSES may pass.
UNITS = ('150\uc6d0|5\ub9cc\uc6d0|3\ucc9c\uc6d0|5\ub9cc \uc6d0|100 \uc6d0|50\ubd88|50 \ubd88|5\ubc31\ubd88|50\ub2ec\ub7ec|5\ucc9c \ub2ec\ub7ec|150\uc5d4|150 \uc5d4|5\ucc9c\uc5d4|3\ub9cc\uc5d4|100\uc720\ub85c|5\ucc9c\uc720\ub85c|100\ud30c\uc6b4\ub4dc|5\ucc9c \ud30c\uc6b4\ub4dc|30%|30 %|30\ud37c\uc13c\ud2b8|30\ud504\ub85c'
         '|30 \ud504\ub85c|3\ubc30|1.5\ubc30|3 \ubc30|3\ud560|3 \ud560|1\uc5b5|10\uc5b5|3\ucc9c\uc5b5|2\uc870|1.5\uc870|2 \uc870|3\ub9cc|30\ub9cc|3 \ub9cc|3\ucc9c\ub9cc|5\ubc31\ub9cc|3x|100k|100$|100 $|100\u20b9|200\uc77c\uc120|200\uc77c \uc774\ub3d9\ud3c9\uade0|50\uac70\ub798\uc77c|5\uc885\ubaa9|3\ubc31%|2\ubc31 \ud37c\uc13c\ud2b8|3\ubc31\ubc30|5\ubc31 \uc885\ubaa9|2\ubc31\uc77c\uc120|3\ucc9c \ub9cc\uc6d0|5\ubc31 \ub9cc \ub2ec\ub7ec|2\ucc9c \uc5b5 \uc6d0'
         '|3\ucc9c\uc870|2\ubc31\uc5ec \uc870|1\ubc31\uc2ed\uc5b5|3\ucc9c \ubc31\ub9cc|1\ubc31\ubd84\uc758 1|100\uc8fc \ucd94\uac00\ub9e4\uc218|5\uac1c \uc885\ubaa9|3\ubd84\uc758 1|10\uc8fc \ub9e4\uc218|10\uc8fc\uc529|10\uc8fc \ub9e4\ub3c4|20 percent|15pct|10bp|100 dollars|100won|100 USD').split('|')
ENDS = ('|\uc740|\ub294|\uc774|\uac00|\uc744|\ub97c|\uc5d0|\uc5d0\uc11c|\uc5d0\uc11c\ub294|\uc5d0\ub294|\uc5d0\ub3c4|\uc758|\ub3c4|\ub9cc|\ub9cc\uc740|\ub9cc\ud07c|\uae4c\uc9c0|\uae4c\uc9c0\ub294|\ubd80\ud130|\ubd80\ud130\ub294|\ub85c|\uc73c\ub85c|\ub85c\ub294|\ubcf4\ub2e4|\ubcf4\ub2e4\ub294|\ucbe4|\uc815\ub3c4|\uc815\ub3c4\uba74|\uc529|\uc774\ub098|\ub098|\ub9c8\ub2e4|\ub2f9|\ubc16\uc5d0|\uc870\ucc28|\ucc98\ub7fc|\uac19\uc774|\ud558\uace0|\uc640|\uacfc|\ub791|\uc774\ub791'
        '|\uc77c \ub54c|\uc77c\ub54c|\uc778 \ub54c|\uc778 \uacbd\uc6b0|\uc77c \uacbd\uc6b0|\uc778\ub370|\uc778\uc9c0|\uc77c\uc9c0|\uc778\uac00|\uc774\uba74|\uba74|\uc774\uace0|\uace0|\uc774\uba70|\uc774\ub77c|\ub77c|\ub77c\uba74|\uc774\ub77c\uba74|\uc774\uc5c8\ub2e4|\uc600\ub2e4|\uc774\ub2e4|\ub2e4|\uc785\ub2c8\ub2e4|\uc774\ub780|\uc778 \uc8fc\uc2dd|\uc77c \uc218|\uc774\uc9c0\ub9cc|\uc774\ub4e0|\ub4e0|\uc5ec\uc11c|\uc774\uc5b4\uc11c|\uc774\ub2c8'
        '| \uc774\uc0c1| \uc774\ud558| \ub118\uac8c|\uc774\uc0c1|\uc774\ud558|\ub118\uac8c|\uc548\ud30e| \uc548\ud30e|\uc548\ucabd|\ub300|\ub300\uc758|\ub300\ub85c|\uc9dc\ub9ac|\uc5b4\uce58|\uac00\ub7c9|\ub0a8\uc9d3|\uc774\ub0b4|\ubbf8\ub9cc|\ucd08\uacfc|\uc218\uc900| \uc218\uc900|\uc120|\uad8c|\uaddc\ubaa8|\ub3cc\ud30c|\uc804\ud6c4|\ub0b4\uc678|\uadfc\ucc98|\uac00\uae4c\uc774').split('|')
DATES = ('2026-12-31|2026.12.31|2026/12/31|2026\ub144 12\uc6d4|2027\ub144 \uc0c1\ubc18\uae30|2027\ub144 \ub9d0|2027\ub144\ub3c4 \ud558\ubc18\uae30|2027 \uc0c1\ubc18\uae30|3\ubd84\uae30|12\uc6d4 31\uc77c|12/31|12/31/2026|1/8|01-31|27.12.31|27-12-31|27\ub144 \ub9d0|01\uc6d4 \ucd08|27 \ub144 \ub9d0|27.1.5|12 - 31|27 . 12 . 31|2026 - 12 - 31|12\uc6d4 \ucd08|12\uc6d4 \uc0c1\uc21c|12\uc6d4 \uc911\uc21c'
         '|12\uc6d4 \ud558\uc21c|12\uc6d4 \ub9d0|12\uc6d4 \uccab\uc9f8 \uc8fc|12\uc6d4 \uc14b\uc9f8 \uc8fc|12\uc6d4 \ub137\uc9f8 \uc8fc|12\uc6d4 \ub9c8\uc9c0\ub9c9 \uc8fc|12\uc6d4\uc5d0|12\uc6d4\ubd80\ud130|12\uc6d4\uae4c\uc9c0').split('|')
DATE_ENDS = '|\uc740|\ub294|\uc774|\uac00|\uc744|\ub97c|\uc5d0|\uc5d0\uc11c|\uc5d0\ub294|\uc5d0\ub3c4|\uc758|\ub3c4|\ub9cc|\uae4c\uc9c0|\ubd80\ud130|\ub85c|\uc73c\ub85c|\ubcf4\ub2e4|\ucbe4|\uacbd|\uaed8|\uc5d4|\ub9c8\ub2e4|\uc774\uba74|\uc774\uace0|\uc778 \ub54c|\uc77c \ub54c|\uc774\uc804|\uc774\ud6c4|\uc804|\ud6c4'.split('|')
GAPS = (' ', '  ', '\t', '\n', '\r\n', '\u00a0', '\u2009', '\u3000', ' \n ')
SWEEP_PASSES = frozenset('100\uc6d0\uace0 150\uc6d0\uace0 3\ucc9c\uc6d0\uace0 50\ubd88\uac00 50\ubd88\uac00\uae4c\uc774 5\ubc31\ubd88\uac00 5\ubc31\ubd88\uac00\uae4c\uc774 3\ud560\ub2f9'.split())


def rules(copies):
    """Rule names hit in any of the copies (NFKC form and fold_text form of task + newline + excerpt), each also seen
    with every run of blanks and emphasis marks as one space."""
    found = set()
    for text in [one for copy in copies for one in (copy, MARK.sub(' ', copy))]:
        if any(m[0] not in OK and not (m[0][-1] == 's' and m[0][:-1] in OK) for m in WORD.finditer(text)):
            found.add('IDEA_SYMBOL')
        if any(p.search(text) for p in AMOUNT) or any(not LENGTH.match(text, m.end()) for m in BIG.finditer(text)):
            found.add('IDEA_AMOUNT')
        if any(p.search(text) for p in DATE):
            found.add('IDEA_DATE')
    return found


def nfkc(text):
    return (unicodedata.normalize('NFKC', text),)


def sweep(check):
    """(number of texts, texts that pass) over UNITS x ENDS and DATES x DATE_ENDS, with every gap in place of a blank."""
    seen = {(unit + end).replace(' ', gap) for units, ends in ((UNITS, ENDS), (DATES, DATE_ENDS))
            for unit in units for end in ends for gap in GAPS}
    return len(seen), sorted(text for text in seen if not check(text))


if __name__ == '__main__':
    for name, rows, want in (('BAD', BAD, True), ('GOOD', GOOD, False), ('GOOD_BUT_CAUGHT', GOOD_BUT_CAUGHT, True),
                             ('BAD_BUT_PASSES', BAD_BUT_PASSES, False)):
        wrong = [t for t in rows if bool(rules(nfkc(t))) != want]
        print(name, len(rows), 'wrong', len(wrong), ascii(wrong))
    total, passed = sweep(lambda text: rules(nfkc(text)))
    print('SWEEP', total, 'passed', len(passed), 'unexpected', ascii([t for t in passed if ' '.join(t.split()).replace(' ', '') not in SWEEP_PASSES]))
