from functools import cache
from typing import TypedDict
import json
from requests import request, Response
from time import sleep
from datetime import datetime
import random
import chime


REALM_MAP = {"LORDAREON": 6}
BUY_USING = {"POINTS": 6}
BASE_HOST = "https://www.warmane.com"


class Character(TypedDict):
    name: str
    id: int
    realm: str


@cache
def get_headers() -> str:
    with open("./headers.json", encoding="utf-8") as f:
        return json.load(f)


@cache
def get_char() -> Character:
    with open("./character.json", encoding="utf-8") as f:
        char = json.load(f)

    if (
        not char.get("id") or
        not char.get("realm") or
        not REALM_MAP.get(char.get("realm").upper())
    ):
        raise Exception("invalid character")

    return char


def s_print(i: int, text: str):
    print(f"#{i} {text}")


def buy_lottery(char: Character) -> Response:
    response = request(
        method="post",
        url=f"{BASE_HOST}/account/lottery",
        headers=get_headers(),
        data=(
            "method=purchase&"
            f"realm={REALM_MAP.get(char["realm"])}&"
            f"character={char["id"]}&"
            f"ticket={BUY_USING["POINTS"]}"
        ),
    )

    response.raise_for_status()

    json_resp = response.json()
    # print(json_resp)

    if json_resp.get("redirect"):
        raise Exception(f"Error: {response.text}\nYour headers might have changed - go update them.")

    if not json_resp.get("messages", {}).get("success"):
        raise Exception(f"Error: {response.text}")

    return response


def buy_all(char: Character):
    i = 1
    while True:
        snooze_time = random.randint(45, 60)

        s_print(i, f"making request at {datetime.now().strftime("%H:%M:%S")} (next one in {snooze_time} secs)")
        response = buy_lottery(char)
        s_print(i, f"status {response.status_code}  -  {response.text}")

        i += 1
        print("-" * 20)
        sleep(snooze_time)


def main():
    try:
        char = get_char()
        buy_all(char)
    except Exception as e:
        print(e)
        chime.error(sync=True)


if __name__ == "__main__":
    main()
