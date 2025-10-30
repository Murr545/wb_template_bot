import emoji


def is_emoji(char: str) -> bool:
    return char in emoji.EMOJI_DATA
