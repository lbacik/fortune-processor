import os
import logging

from fortune_client import get_data, Parameters

from fortune_processor.abc_destination import AbstractDestination
from fortune_processor.fortune import Fortune

root_language_exceptions: dict[str, str] = {
    "brasil": "br",
    "chinese": "zh",
    "computer": "es",
    "luka": "it",
    "luttazi": "it",
    "italia": "it",
    "itatrek": "it",
}


def map_exceptions(item: str, default_language: str, language_exceptions: dict) -> str:
    try:
        language: str = language_exceptions[item]
    except KeyError:
        language: str = default_language

    return language


def populate(
        destination: AbstractDestination,
        path: str | None = None,
        language: str = 'en',
        language_exceptions: dict | None = root_language_exceptions,
    ) -> None:

    logging.info(f"Processing: {path}")

    if path is None:
        path = ''

    data = get_data(Parameters(
        url=os.getenv('FORTUNE_API'),
        explore=True,
        recursive=False,
        path=(path,),
        index=None,
    ))

    for item in data:
        if item.isDirectory:
            for fortune_path in item.content:
                populate(destination, item.path + fortune_path, language)
            continue

        first_path_element = item.path.split('/')[0]
        if len(first_path_element) == 2:
            language = first_path_element
        elif language_exceptions is not None:
            language = map_exceptions(item.path, language, language_exceptions)

        i: int = 0
        fortune_list: list[Fortune] = []
        for fortune in item.content:
            fortune_list.append(
                Fortune(
                    fortune=fortune,
                    file=item.path,
                    index=i,
                    length=len(fortune),
                    language=language,
                    text_hash=str(hash(fortune)),
                )
            )
            i += 1

        logging.info('language: %s, file: %s, fortunes: %d', language, item.path, len(fortune_list))
        destination.populate(fortune_list)

