import argparse
from fortune_processor.destination.es import *
from fortune_processor.destination.pg_rag import *
from fortune_processor.destination.langchain_pg import *
from fortune_processor.populate import populate
from dotenv import load_dotenv


logging.basicConfig(level=logging.INFO)


parser : argparse.ArgumentParser = argparse.ArgumentParser()
parser.add_argument('--env-file', type=str, help='env file path', default='.env')
parser.add_argument('--dst', type=str, help='')
parser.add_argument('--test', action='store_true', help='Ping the server')
parser.add_argument('--init', action='store_true', help='Get info about the server')
parser.add_argument('--populate', nargs='?', const=True, default=False, help='Populate')


# args : argparse.Namespace = parser.parse_args()
args, unknown = parser.parse_known_args()

opt_dict = {}
i = 0
while i < len(unknown):
    if unknown[i].startswith('--opt-'):
        key = unknown[i][6:]
        if i + 1 < len(unknown) and not unknown[i + 1].startswith('--'):
            opt_dict[key] = unknown[i + 1]
            i += 2
        else:
            opt_dict[key] = True
            i += 1
    else:
        i += 1


def instantiate_destination(destination: str) -> AbstractDestination:
    for item in AbstractDestination.__subclasses__():
        if item.name() == destination.lower():
            return item()

    print(
        f"Unknown destination: {destination}, "
        f"known destinations: {', '.join(c.name() for c in AbstractDestination.__subclasses__())}"
    )
    exit(1)

def main():

    if args.env_file:
        load_dotenv(args.env_file)
    else:
        load_dotenv()

    destination: AbstractDestination = instantiate_destination(args.dst)
    destination.set_options(opt_dict)

    if args.test:
        print(destination.test_connection())

    if args.init:
        print(destination.init())

    if args.populate:
        print('Populating destination %s' % destination.name())
        populate(destination, args.populate if isinstance(args.populate, str) else None)


if __name__ == '__main__':
    main()