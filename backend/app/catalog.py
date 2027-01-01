"""The names of the designs and colors in Arabic and Persian.

They fill an empty catalog (scripts/populate_design_data.py) and a catalog from before
there were three languages (migration 0006). After that, the names live in the database.
"""
DESIGNS = {
    "Column": ("عمود", "ستون"),
    "Oval": ("بيضاوي", "بیضی"),
    "Woven": ("منسوج", "بافته"),
    "Bubbles": ("فقاعات", "حباب"),
    "Half Moon": ("نصف قمر", "نیم‌ماه"),
    "Medallion": ("ميدالية", "مدالیون"),
    "Capsule": ("كبسولة", "کپسول"),
    "Ribbon": ("شريط", "روبان"),
    "Wave": ("موجة", "موج"),
    "Five Panel": ("خمس حشوات", "پنج قاب"),
    "Twin Arch": ("قوس مزدوج", "قوس دوتایی"),
    "Arch": ("قوس", "قوس"),
    "Diamond": ("معيّن", "لوزی"),
    "Ladder": ("سلّم", "نردبان"),
    "Six Panel": ("ست حشوات", "شش قاب"),
    "Two Panel": ("حشوتان", "دو قاب"),
    "Inlay": ("تطعيم", "معرق"),
}
COLORS = {
    "White Oak": ("بلوط أبيض", "بلوط سفید"),
    "Natural Oak": ("بلوط طبيعي", "بلوط طبیعی"),
    "Honey Oak": ("بلوط عسلي", "بلوط عسلی"),
    "Gray Oak": ("بلوط رمادي", "بلوط خاکستری"),
    "Smoked Oak": ("بلوط مدخّن", "بلوط دودی"),
    "Ash": ("دردار", "زبان گنجشک"),
    "Beech": ("زان", "راش"),
    "Cherry": ("كرز", "گیلاس"),
    "Teak": ("ساج", "ساج"),
    "Mahogany": ("ماهوجني", "ماهون"),
    "Walnut": ("جوز", "گردو"),
    "Wenge": ("وينجي", "ونگه"),
    "Dark Brown": ("بني داكن", "قهوه‌ای تیره"),
    "Light Gray": ("رمادي فاتح", "خاکستری روشن"),
    "Black": ("أسود", "مشکی"),
    "White": ("أبيض", "سفید"),
    # No longer offered, but older requests use them
    "Oak": ("بلوط", "بلوط"),
    "White Ash": ("دردار أبيض", "زبان گنجشک سفید"),
    "Original Material": ("الخامة الأصلية", "متریال اصلی"),
}


def design_rows():
    """(number, name, Arabic name, Persian name). The number is the one in the 3D model: design 1 is the mesh d_1."""
    for number, (name, others) in enumerate(DESIGNS.items(), 1):
        yield number, *(f"D{number} {text}" for text in (name, *others))
