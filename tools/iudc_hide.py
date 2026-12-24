"""Removes contact details from texts before they are published."""
import re
def hide(t,seven):   # contact details are not part of the record
    t=re.sub(r'[\w.+!-]+@ ?[\w-]+\.[\w.-]*\w','[e-mail removed]',t); t=re.sub(r'(?<![\d-])\(?\d{3}\)?[-. /]{1,2}\d{3}[-. ]\d{4}(?!\d)','[phone removed]',t)
    return re.sub(r'(?<![\d-])[2-9]\d\d-\d{4}(?![\d-])','[phone removed]',t) if seven else t
