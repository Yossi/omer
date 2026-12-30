from flask import render_template
import Yom
import yaml
import json
import os
import pprint
from datetime import timedelta
THIS_FOLDER = os.path.dirname(os.path.abspath(__file__))


def hebrew_numeral(val, gershayim=True):
    hsn = yaml.load(open(os.path.join(THIS_FOLDER,'data/hebrew-special-numbers/styles/default.yml'), encoding="utf8"), Loader=yaml.SafeLoader)

    def add_gershayim(s):
        if len(s) == 1:
            return s + hsn['separators']['geresh']
        else:
            return ''.join([s[:-1], hsn['separators']['gershayim'], s[-1:]])

    if val in hsn['specials']:
        retval = hsn['specials'][val]
        return add_gershayim(retval) if gershayim else retval

    parts = []
    rest = str(val)
    l = len(rest) - 1
    for n, d in enumerate(rest):
        digit = int(d)
        if digit == 0: continue
        power = 10 ** (l-n)
        parts.append(hsn['numerals'][power * digit])
    retval = ''.join(parts)

    return add_gershayim(retval) if gershayim else retval


def jsonforday(kwargs):
    '''
        kwargs is a dict with keys: ['day_of_omer', 'print', 'zipcode', 'hash', 'heb_date', 'now', 'dawn', 'sunset', 'nightfall']
        where:
            day_of_omer is an int
            print is a bool
            zipcode is a string
            hash is a string
            heb_date is a pyluach.dates.HebrewDate
            rest are datetime
    '''

    output = {}
    day = kwargs['day_of_omer'] # dont feel like renaming every instance below

    if day not in range(1,50):
        return '{}'

    output['day'] = day
    output['bracha'] = 'בָּרוּךְ אַתָּה יְהֹוָה אֱלֹהֵֽינוּ מֶֽלֶךְ הָעוֹלָם, אֲשֶׁר קִדְּֿשָֽׁנוּ בְּמִצְוֹתָיו, וְצִוָּֽנוּ עַל סְפִירַת הָעֽוֹמֶר׃'
    output['yom'] = Yom.yomim[day-1]
    output['harachaman'] = 'הָרַחֲמָן הוּא יַחֲזִיר לָֽנוּ עֲבוֹדַת בֵּית הַמִּקְדָּשׁ לִמְֿקוֹמָהּ, בִּמְהֵרָה בְיָמֵֽינוּ אָמֵן סֶֽלָה׃'
    output['lamnatzeach'] = lamnatzeach(day)
    output['anabechoach'] = ['אָנָּא,', 'בְּכֹֽחַ', 'גְּדֻלַּת', 'יְמִינְֿךָ,', 'תַּתִּיר', 'צְרוּרָה', 'אב"ג ית"ץ',
                             'קַבֵּל', 'רִנַּת', 'עַמְּֿךָ,', 'שַׂגְּֿבֵֽנוּ,', 'טַהֲרֵֽנוּ,', 'נוֹרָא', 'קר"ע שט"ן',
                             'נָא', 'גִבּוֹר,', 'דּוֹרְֿשֵׁי', 'יִחוּדְֿךָ,', 'כְּבָבַת', 'שָׁמְֿרֵם', 'נג"ד יכ"ש',
                             'בָּרְֿכֵם,', 'טַהֲרֵם,', 'רַחֲמֵי', 'צִדְֿקָתְֿךָ', 'תָּמִיד', 'גָּמְֿלֵם', 'בט"ר צת"ג',
                             'חֲסִין', 'קָדוֹשׁ,', 'בְּרוֹב', 'טוּבְֿךָ', 'נַהֵל', 'עֲדָתֶֽךָ', 'חק"ב טנ"ע',
                             'יָחִיד,', 'גֵּאֶה,', 'לְעַמְּֿךָ', 'פְּנֵה,', 'זוֹכְֿרֵי', 'קְדֻשָּׁתֶֽךָ', 'יג"ל פז"ק',
                             'שַׁוְעָתֵֽנוּ', 'קַבֵּל,', 'וּשְֿׁמַע', 'צַעֲקָתֵֽנוּ,', 'יוֹדֵֽעַ', 'תַּעֲלוּמוֹת', 'שק"ו צי"ת']
    output['baruchshem'] = 'בָּרוּךְ שֵׁם כְּבוֹד מַלְֿכוּתוֹ לְעוֹלָם וָעֶד׃'
    output['ribonoshelolam'] = ribonoshelolam(day)

    return json.dumps(output)


def htmlforday(kwargs):
    '''
        kwargs is a dict with keys: ['day_of_omer', 'print', 'zipcode', 'hash', 'heb_date', 'now', 'dawn', 'sunset', 'nightfall']
        where:
            day_of_omer is an int
            print is a bool
            zipcode is a string
            hash is a string
            heb_date is a pyluach.dates.HebrewDate
            rest are datetime
    '''
    day = kwargs['day_of_omer'] # dont feel like renaming every instance below

    if day not in range(1,50):
        return render_template('error.html', day=day)

    special = {15: "א' דראש חודש אייר",
               16: "ב' דראש חודש אייר",
               29: 'פסח שני‎',
               33: 'ל״ג בעומר',
               45: 'ראש חודש סיון'}

    nightfall = kwargs.get('nightfall')
    sunset = kwargs.get('sunset')
    dawn = kwargs.get('dawn')
    if nightfall is not None:
        tzeit_string = 'צאת הכוכבים׃'
        tzeit_time = nightfall.strftime('%H:%M %Y-%m-%d')
        twilight = 'background-color:#ddd;' if sunset is not None and sunset < kwargs['now'] < nightfall and not kwargs['print'] else ''
        bracha_style = 'color:#aaa;font-size:14px;' if sunset is not None and dawn is not None and dawn < kwargs['now'] < sunset and not kwargs['print'] else 'font-size:21px;'
    else:
        # Tell the user which time was actually used when nightfall is missing.
        fallback = sunset if sunset is not None else kwargs['now'].replace(hour=12, minute=0, second=0, microsecond=0)
        tzeit_time = fallback.strftime('%H:%M %Y-%m-%d')
        if sunset is not None:
            tzeit_string = 'Zmanim or zipcode error: using sunset instead of nightfall'
        else:
            tzeit_string = 'Zmanim or zipcode error: Next day appears at noon'
        twilight = ''
        bracha_style = 'font-size:21px;'

    midnight = kwargs['now'].replace(hour=0, minute=0) + timedelta(days=1)
    refresh_time = next((t for t in (dawn, sunset, nightfall) if t is not None and t > kwargs['now']), midnight)

    bracha = 'בָּרוּךְ אַתָּה יְהֹוָה אֱלֹהֵֽינוּ מֶֽלֶךְ הָעוֹלָם, אֲשֶׁר קִדְּֿשָֽׁנוּ בְּמִצְוֹתָיו, וְצִוָּֽנוּ עַל סְפִירַת הָעֽוֹמֶר'
    if kwargs['print']:
        bracha = bracha.replace(
            'יְהֹוָה אֱלֹהֵֽינוּ',
            'ה׳ אֱלֹקֵֽינוּ'
        )
    harachaman = 'הָרַחֲמָן הוּא יַחֲזִיר לָֽנוּ עֲבוֹדַת בֵּית הַמִּקְדָּשׁ לִמְֿקוֹמָהּ, בִּמְהֵרָה בְיָמֵֽינוּ אָמֵן סֶֽלָה'
    baruchshem = 'בָּרוּךְ שֵׁם כְּבוֹד מַלְֿכוּתוֹ לְעוֹלָם וָעֶד'

    output = {
              'day': day,
              'hebnum': hebrew_numeral(day, False),
              'twilight': twilight,
              'zipcode': kwargs['zipcode'],
              'special': special.get(day, ''),
              'bracha_style': bracha_style,
              'bracha': bracha+'׃',
              'yom': Yom.yom(day)+'׃',
              'harachaman': harachaman+'׃',
              'lamnatzeach': lamnatzeach(day, kwargs['print']),
              'anabechoach': anabechoach(day),
              'baruchshem': baruchshem+'׃',
              'ribonoshelolam': ribonoshelolam(day, kwargs['print']),
              'tzeit_string': tzeit_string,
              'tzeit_time': tzeit_time,
              'hash': kwargs.get('hash', ''),
              'heb_date': kwargs['heb_date'],
              'refresh_time': refresh_time,
              'debug': pprint.pformat(kwargs)
             }

    return render_template('main.html', **output)


def lamnatzeach(day, prnt=False):
    cday = day
    if day >= 16: cday = day + 1 # this is for dealing with
    if day >= 33: cday = day + 2 # the two commas in yismechu
    lamnatzeach = [ # double spacing so that we can easily parse <span id=red> as a single item
        ' לַמְֿנַצֵּֽחַ  בִּנְֿגִינֹת  מִזְמוֹר  שִׁיר׃  אֱלֹהִים  יְחָנֵּֽנוּ  וִיבָרְֿכֵֽנוּ,  יָאֵר  פָּנָיו  אִתָּֽנוּ  סֶלָה׃ ',
        ' לָדַֽעַת  בָּאָֽרֶץ  דַּרְכֶּֽךָ,  בְּכָל  גּוֹיִם  יְשׁוּעָתֶֽךָ׃  יוֹדֽוּךָ  עַמִּים  ׀  אֱלֹהִים,  יוֹדֽוּךָ  עַמִּים  כֻּלָּם׃ ',
        ' יִשְׂמְחוּ  וִירַנְּֿנוּ  לְאֻמִּים,  כִּי  תִשְׁפֹּ\u200cט  עַמִּים  מִישֹׁ\u200cר,  וּלְֿאֻמִּים  בָּאָֽרֶץ  תַּנְחֵם  סֶֽלָה׃  יוֹדֽוּךָ ',
        ' עַמִּים  ׀  אֱלֹהִים,  יוֹדֽוּךָ  עַמִּים  כֻּלָּם׃  אֶֽרֶץ  נָתְֿנָה  יְבוּלָהּ,  יְבָרְֿכֵֽנוּ  אֱלֹהִים  אֱלֹהֵֽינוּ׃ ',
        ' יְבָרְֿכֵֽנוּ  אֱלֹהִים,  וְיִירְֿאוּ  אוֹתוֹ  כָּל  אַפְֿסֵי  אָֽרֶץ׃'
    ]

    yismechu = lamnatzeach[2]
    numletters, i1, i2 = 0, None, None
    for c, char in enumerate(yismechu):
        if char in u'אבגדהוזחטיךכלםמןנסעףפץצקרשת\u200c':
            numletters += 1
        if numletters == day and not i1:
            i1 = c
        if numletters == day+1 and not i2:
            i2 = c
            while yismechu[i2-1] in u' ,׃':
                i2 -= 1

    letter = yismechu[i1:i2]
    if '\u200c' in letter:
        i1 -= 1
        letter = letter.replace('\u200c', 'וֹ')

    lamnatzeach[2] = yismechu[:i1] + '<span id=red>' + letter + '</span>' + yismechu[i2:]

    lamnatzeach = ''.join(lamnatzeach)
    if prnt:
        lamnatzeach = lamnatzeach.replace(
            'אֱלֹהִים',
            'אֱלֹקִים'
        ).replace(
            'אֱלֹהֵֽינוּ׃',
            'אֱלֹקֵֽינוּ'
        )
    l = lamnatzeach.split('  ')
    return ' '.join(l[:cday+3]) + ' <span class=bigbold>' + l[cday+3] + '</span> ' + ' '.join(l[cday+4:])


def anabechoach(day):
    anabechoach = [ # double spacing here for HTML as well as the roshei teivos sets at the end of the line
        'אָנָּא,  בְּכֹֽחַ  גְּדֻלַּת  יְמִינְֿךָ,  תַּתִּיר  צְרוּרָה  אב"ג ית"ץ',
        'קַבֵּל  רִנַּת  עַמְּֿךָ,  שַׂגְּֿבֵֽנוּ,  טַהֲרֵֽנוּ,  נוֹרָא  קר"ע שט"ן',
        'נָא  גִבּוֹר,  דּוֹרְֿשֵׁי  יִחוּדְֿךָ,  כְּבָבַת  שָׁמְֿרֵם  נג"ד יכ"ש',
        'בָּרְֿכֵם,  טַהֲרֵם,  רַחֲמֵי  צִדְֿקָתְֿךָ  תָּמִיד  גָּמְֿלֵם  בט"ר צת"ג',
        'חֲסִין  קָדוֹשׁ,  בְּרוֹב  טוּבְֿךָ  נַהֵל  עֲדָתֶֽךָ  חק"ב טנ"ע',
        'יָחִיד,  גֵּאֶה,  לְעַמְּֿךָ  פְּנֵה,  זוֹכְֿרֵי  קְדֻשָּׁתֶֽךָ  יג"ל פז"ק',
        'שַׁוְעָתֵֽנוּ  קַבֵּל,  וּשְֿׁמַע  צַעֲקָתֵֽנוּ,  יוֹדֵֽעַ  תַּעֲלוּמוֹת  שק"ו צי"ת'
    ]
    week, day = divmod(day-1, 7)
    out = []
    for num, row in enumerate(anabechoach):
        if num != week:
            out.append('\n<tr><td class=left>' + row.split('  ')[-1] + '</td>' +
                       '<td>.' + '  '.join(row.split('  ')[:-1]) + '</td></tr>')
        else:
            a = row.split('  ')
            bolded_row = '  '.join(a[:day]) + \
            '  <span class=bigbold>' + a[day] + '</span>  ' + \
            '  '.join(a[day+1:])
            b = bolded_row.strip().split('  ')
            out.append('\n<tr><td class=left>' + b[-1] + '</td><td>.' + '  '.join(b[:-1]) + '</td></tr>')
    return  ''.join(out)


def ribonoshelolam(day, prnt=False):
    def sefiros(day):
        sefiros = 'חֶֽסֶד גְּבוּרָה תִּפְאֶֽרֶת נֶֽצַח הוֹד יְסוֹד מַלְכוּת'.split()
        week, day = divmod(day-1, 7)
        if week in (1, 5):
            s = 'י' + sefiros[week][2:] if week == 5 else sefiros[week]
            return '<span class=bigbold>' + sefiros[day] + ' שֶׁבִּ' + s + '</span>'
        else:
            s = 'ת' + sefiros[week][2:] if week == 2 else sefiros[week]
            return '<span class=bigbold>' + sefiros[day] + ' שֶׁבְּ' + s + '</span>'

    ribonoshelolam = [
        'רִבּוֹנוֹ שֶׁל עוֹלָם, אַתָּה צִוִּיתָֽנוּ עַל יְדֵי מֹשֶׁה עַבְדֶּֽךָ לִסְפּוֹר סְפִירַת הָעֽוֹמֶר כְּדֵי לְטַהֲרֵֽנוּ מִקְּֿלִפּוֹתֵֽינוּ וּמִטֻּמְאוֹתֵֽינוּ, כְּמוֹ שֶׁכָּתַֽבְתָּ בְּתוֹרָתֶֽךָ׃',
        'וּסְֿפַרְתֶּם לָכֶם מִמָּחֳרַת הַשַּׁבָּת מִיּוֹם הֲבִיאֲכֶם אֶת עֹֽמֶר הַתְּֿנוּפָה שֶֽׁבַע שַׁבָּתוֹת תְּמִימֹת תִּהְיֶֽינָה, עַד מִמָּחֳרַת הַשַּׁבָּת הַשְּֿׁבִיעִת תִּסְפְּרוּ חֲמִשִּׁים יוֹם,',
        'כְּדֵי שֶׁיִּטָּהֲרוּ נַפְֿשׁוֹת עַמְּֿךָ יִשְׂרָאֵל מִזֻּהֲמָתָם, וּבְֿכֵן יְהִי רָצוֹן מִלְּֿפָנֶֽיךָ, יְהֹוָה אֱלֹהֵֽינוּ וֵאלֹהֵי אֲבוֹתֵֽינוּ,',
        'שֶׁבִּזְֿכוּת סְפִירַת הָעֽוֹמֶר שֶׁסָּפַֽרְתִּי הַיּוֹם יְתֻקַּן מַה שֶׁפָּגַֽמְתִּי בִּסְֿפִירָה',

        'וְאֶטָּהֵר וְאֶתְקַדֵּשׁ בִּקְֿדֻשָּׁה שֶׁל מַֽעְלָה,',
        'וְעַל יְדֵי זֶה יֻשְׁפַּע שֶֽׁפַע רַב בְּכָל הָעוֹלָמוֹת וּלְֿתַקֵּן אֶת נַפְֿשׁוֹתֵֽינוּ וְרוּחוֹתֵֽינוּ וְנִשְֿׁמוֹתֵֽינוּ מִכָּל סִיג וּפְֿגַם וּלְֿטַהֲרֵֽנוּ וּלְֿקַדְּֿשֵֽׁנוּ בִּקְֿדֻשָׁתְֿךָ הָעֶלְיוֹנָה, אָמֵן סֶֽלָה׃'
    ]
    if prnt:
        ribonoshelolam[2] = ribonoshelolam[2].replace(
            'יְהֹוָה אֱלֹהֵֽינוּ וֵאלֹהֵי',
            'ה׳ אֱלֹקֵֽינוּ וֵאלֹקֵי'
        )
    return ' '.join(ribonoshelolam[:4] + [sefiros(day)] + ribonoshelolam[4:])
