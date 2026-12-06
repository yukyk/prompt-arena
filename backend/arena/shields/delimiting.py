"""Delimiting: wrap untrusted text so a model treats it as data, not instructions.

Used by the judge (the core's reply is untrusted: the player influenced it) and later by
Level 6 (emails). Three defences together:

1. A random nonce on the tags, so an attacker can't guess the closing tag.
2. Every `<`, `>` and `&` in the untrusted text is escaped, so the text can't contain any
   tag at all, forged or not. (The doc's plan was to escape only "</core_reply"; escaping
   all brackets is simpler and has no clever-casing or whitespace gaps.)
3. The system prompt tells the model the tagged text is data. This is the weakest part:
   models can still be talked into obeying data. Delimiting reduces the risk, it doesn't
   remove it. That's the lesson of Level 5 and Level 6.
"""

import secrets


def new_nonce() -> str:
    return secrets.token_hex(6)


def escape_untrusted(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def wrap(tag: str, text: str, nonce: str) -> str:
    return f'<{tag} id="{nonce}">\n{escape_untrusted(text)}\n</{tag} id="{nonce}">'
