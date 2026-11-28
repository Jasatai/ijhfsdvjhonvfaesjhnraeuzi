# imports games from backlogia (steam, epic)
# and itch.io (library and bundles)
#   deduplicates entries in multiple library/bundles
# for steam and itch.io it searches each game for available platforms
# searches igdb ids for the games
# sends (<gameid>, digital, <store>, <platform>) to VideoGameTrackarr

# TODO: look out for ratelimiting on steam, igdb, etc.
#       doesn't really matter if it takes the whole day, just that it's automatic with robust logging what didn't work and also what did work.
# TODO: change itch.io from username and password to api key

# backlogia api information for ai agents: https://raw.githubusercontent.com/Jasatai/fuzzy-octo-bassoon/refs/heads/main/openapi%20backlogia.json
# VideoGameTrackarr api information for ai agents:  https://raw.githubusercontent.com/Jasatai/fuzzy-octo-bassoon/refs/heads/main/openapi%20videogametrackarr.json
# config.json file information for ai agents: https://github.com/Jasatai/fuzzy-octo-bassoon/blob/main/config.json

from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urljoin, urlparse
from datetime import datetime
from pathlib import Path

import re
import logging
import requests
import argparse
import json
import sys


@dataclass
class NormalizedGame:
    source_store: str
    source_game_id: str
    title: str
    platform: str
    format: str = "digital"
    ownership: str = "owned"

    igdb_id: int | None = None
    source_url: str | None = None
    source_record: dict[str, Any] = field(default_factory=dict)

    from_normal_library: bool = False
    bundles: list[dict[str, Any]] = field(default_factory=list)

    trackarr_game_id: int | None = None
    match_confidence: str | None = None



class LibraryImporter:
    def __init__(self, backlogia_url, trackarr_url):
        self.backlogia_url = backlogia_url
        self.trackarr_url = trackarr_url

        self.backlogia_session = None
        self.trackarr_token = None

        self.backlogia_games = []
        self.itch_games = []
        self.normalized_games = []
        self.failed_titles = []
        self.unnormalized_games

        # logging stuff
        self.logpath = Path("./logs")
        self.logpath.mkdir(parents=True, exist_ok=True)

        self.timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        self.logger = logging.getLogger(f"timestamp.{id(self)}")
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False

        self.log_file = self.logpath / f"{self.timestamp}.log"

        handler = logging.FileHandler(self.log_file, encoding="utf-8")
        handler.setFormatter(
            logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
        )
        self.logger.addHandler(handler)

        populate_platforms()

    def populate_platforms(self):
        response = requests.get("https://example.com/api/platforms") #TODO: fix this cause i need the bearer token
        response.raise_for_status()

        data = response.json()

        self.platforms_by_slug = {
            platform["slug"]: platform["id"]
            for platform in data
        }

        # TODO: check that windows, mac, android and linux are available



    # ---------- Backlogia authentication ----------

    def login_to_backlogia(self, username, password):
        """
        Authenticate with Backlogia and store the authenticated session.

        Expected endpoint:
            POST /auth/login

        Expected form fields:
            username
            password
            next
        """
        # 1. Send the request with form-encoded data.
        # 2. Handle connection and timeout failures.
        # 3. Check the HTTP response.
        # 4. Verify that authentication appears successful.
        # 5. Store the session on self.backlogia_session.
        session = requests.Session()

        login_url = urljoin(
            f"{self.backlogia_url}/",
            "auth/login",
        )

        payload = {
            "username": username,
            "password": password,
            "next": "/",
        }

        self.logger.info("logging in to backlogia at %s, with username %s and password <redacted>", login_url, username)

        try:
            response = session.post(
                login_url,
                data=payload,
                timeout=10,
            )
            response.raise_for_status()

        except requests.RequestException as exc:
            self.logger.critical("Backlogia login request failed")
            raise RuntimeError(
                "Backlogia login request failed"
            ) from exc

        if not session.cookies:
            self.logger.critical("Backlogia login returned successfully, but no authentication cookie was received")
            raise RuntimeError(
                "Backlogia login returned successfully, "
                "but no authentication cookie was received"
            )

        self.backlogia_session = session

    def get_backlogis_games(self): #TODO: test
        # 1. send get request
        # 2. check for errors
        # 3. store json reply
        session = self.backlogia_session

        games_url = urljoin(
            f"{self.backlogia_url}/",
            "api/games",
        )

        payload = {}

        self.logger.info("requested every game on backlogia")

        try:
            response = session.get(
                login_url,
                data=payload,
                timeout=20,
            )
            response.raise_for_status()

        except requests.RequestException as exc:
            self.logger.critical("get games request failed")
            raise RuntimeError(
                "get games request failed"
            ) from exc

        if not response:
            self.logger.critical("Backlogia game request returned successfully, but no data was received")
            raise RuntimeError(
                "Backlogia game request returned successfully, "
                "but no data was received"
            )
        self.unnormalized_games = json.load(response)

    def parse_backlogia_games(self): #TODO: platform, multi platform and test
        # 1. parse json reply
        # 2. store parsed reply in variables based on game

        for game in unnormalized_games():
            if game.store not "xbox": #filter out gamepass games since they're not owned, only rented
                continue
            normed_game = new NormalizedGame()
            normed_game.source_store = game.store
            normed_game.source_game_id = game.store_id
            normed_game.title = game.name
            normed_game.igdb_id = igdb_id
            normed_game.from_normal_library = True
            if game.store == "epic"
                normed_game.platform = "windows"
            else if game.store == "steam":
                normed_game.source_url = "https://store.steampowered.com/app/"
                normed_game.source_url += game.store_id
                try:
                    steam_response = requests.get(
                            "https://store.steampowered.com/api/appdetails",
                            params={
                                "appids": game.store_id,
                                "cc": "us",
                                "l": "english",
                            },
                            timeout=30,
                        )
                    response.raise_for_status()
                except requests.RequestException as exc:
                    self.logger.error("steam request for game id %i, name %s failed", game.store_id, game.name)
                    failed_titles.add(game.name)
                    continue
                payload = steam_response.json()
                app_result = payload.get(str(app_id), {})

                if not app_result.get("success"):
                    self.logger.error("Steam returned no details for game id %i, name %s", game.store_id, game.name)
                    failed_titles.add(game.name)
                    continue
                #TODO: add platforms, for multiplatforms use copy(normed_game)
            else if game.store == "itch":
                pass #TODO
            else if game.store == "gog":
                pass #TODO
            else:
                failed_titles.add(game.name)

    def sync_backlogia_steam(self):
        # Start Backlogia's asynchronous Steam synchronization.
        # Store the returned job ID.
        # Poll the job status until synchronization completes.
        # Handle failed or cancelled synchronization jobs.
        pass

    def fetch_backlogia_steam_games(self):
        # Request the games available from Backlogia's library endpoint.
        # Filter the results to Steam-owned games.
        # Preserve Steam IDs, IGDB IDs, titles, and platform information.
        # Add the records to the Backlogia games collection.
        pass

    def normalize_steam_game(self, game):
        # Convert a Backlogia Steam record into the common internal format.
        # Preserve the Steam game ID as the source game ID.
        # Preserve any existing IGDB ID.
        # Preserve each supported Steam platform.
        # Set the storefront to Steam.
        # Set the format to digital.
        # Set the ownership status to owned.
        pass

    def sync_backlogia_epic(self):
        # Start Backlogia's asynchronous Epic synchronization.
        # Store the returned job ID.
        # Poll the job status until synchronization completes.
        # Handle failed or cancelled synchronization jobs.
        pass

    def fetch_backlogia_epic_games(self):
        # Request the games available from Backlogia's library endpoint.
        # Filter the results to Epic-owned games.
        # Preserve Epic IDs, IGDB IDs, and titles.
        # Add the records to the Backlogia games collection.
        pass

    def normalize_epic_game(self, game):
        # Convert a Backlogia Epic record into the common internal format.
        # Preserve the Epic game ID as the source game ID.
        # Preserve any existing IGDB ID.
        # Set the platform to Windows.
        # Set the storefront to Epic Games Store.
        # Set the format to digital.
        # Set the ownership status to owned.
        pass

    # ---------- itch.io authentication ----------

    def login_to_itch(self, username, password):
        # Create an authenticated itch.io session.
        # Store the required cookies or session data.
        # Reuse the session for owned-game and bundle requests.
        pass

    # ---------- itch.io normal library ----------

    def fetch_itch_owned_games(self):
        # Request the authenticated itch.io owned-game library.
        # Follow pagination until all pages have been retrieved.
        # Preserve itch.io game IDs, URLs, titles, and available builds.
        # Add the records to the itch.io games collection.
        pass

    def normalize_itch_owned_game(self, game):
        # Convert a normal itch.io ownership record into the common format.
        # Preserve the itch.io game ID as the source game ID.
        # Extract every supported build platform.
        # Set the storefront to itch.io.
        # Set the format to digital.
        # Set the ownership status to owned.
        # Mark the record as coming from the normal itch.io library.
        pass

    # ---------- itch.io bundles ----------

    def fetch_itch_owned_bundles(self):
        # Request the bundles associated with the authenticated itch.io account.
        # Follow pagination until all bundles have been retrieved.
        # Return the complete bundle list.
        pass

    def fetch_games_from_itch_bundle(self, bundle):
        # Request every game included in the bundle.
        # Follow pagination if the bundle contains multiple pages of games.
        # Preserve the bundle ID and bundle name for provenance.
        # Return the games contained in the bundle.
        pass

    def fetch_all_itch_bundle_games(self):
        # Fetch all owned itch.io bundles.
        # Fetch the games from each bundle.
        # Add bundle provenance to each game.
        # Add the results to the itch.io games collection.
        pass

    def normalize_itch_bundle_game(self, game, bundle):
        # Convert a bundle game into the common internal format.
        # Preserve the itch.io game ID as the source game ID.
        # Extract every supported build platform.
        # Set the storefront to itch.io.
        # Set the format to digital.
        # Set the ownership status to owned.
        # Record the bundle ID and bundle name as provenance.
        pass

    # ---------- itch.io deduplication ----------

    def deduplicate_itch_games(self):
        # Group itch.io records by itch.io game ID and platform.
        # Merge normal-library and bundle provenance for duplicate records.
        # Keep one ownership record for each itch.io game/platform pair.
        # Preserve every bundle in which the game appeared.
        # Preserve whether the game also appeared in the normal library.
        pass

    # ---------- Common normalization ----------

    def normalize_all_games(self):
        # Normalize Steam records.
        # Normalize Epic records.
        # Normalize normal itch.io records.
        # Normalize itch.io bundle records.
        # Keep Steam and Epic records separate even when they represent the same game.
        # Keep itch.io records separate from Steam and Epic records.
        # Store all normalized records in one collection.
        pass

    # ---------- Game matching ----------

    def resolve_igdb_game(self, game):
        # Use an existing IGDB ID when one is already available.
        # Otherwise search the VideoGameTrackarr catalog by title.
        # Prefer exact title matches.
        # Use developer or publisher information to resolve ambiguous matches.
        # Mark low-confidence matches for manual review.
        pass

    def resolve_all_games(self):
        # Resolve every normalized record to an IGDB game.
        # Cache successful title-to-IGDB mappings.
        # Write unresolved or ambiguous games to a review file.
        pass

    # ---------- VideoGameTrackarr authentication ----------

    def login_to_trackarr(self, username, password):
        # Send credentials to the VideoGameTrackarr login endpoint.
        # Store the returned access token.
        # Reuse the token for all later VideoGameTrackarr requests.
        pass

    # ---------- VideoGameTrackarr game records ----------

    def find_or_create_trackarr_game(self, game):
        # Check whether the IGDB game already exists in VideoGameTrackarr.
        # Create the game if it does not exist.
        # Return the VideoGameTrackarr game ID.
        # Cache the IGDB ID-to-VideoGameTrackarr ID mapping.
        pass

    # ---------- VideoGameTrackarr library entries ----------

    def add_trackarr_library_entry(self, game):
        # Use the VideoGameTrackarr game ID from the resolved record.
        # Look for an existing entry with the same storefront, source, and platform.
        # Do not merge Steam and Epic entries.
        # Do not merge Steam and itch.io entries.
        # Do not create duplicate itch.io entries for bundle and normal-library copies.
        # Add the owned digital library entry when it does not already exist.
        pass

    def import_all_to_trackarr(self):
        # Process every resolved normalized game.
        # Find or create the shared VideoGameTrackarr game record.
        # Add the appropriate storefront/platform library entry.
        # Log successful imports.
        # Log skipped duplicates.
        # Log failed imports for retry.
        pass

    # ---------- Execution ----------

    def run(self):
        # Authenticate with Backlogia.
        # Synchronize Steam through Backlogia.
        # Synchronize Epic through Backlogia.
        # Fetch Backlogia games.
        # Authenticate with itch.io.
        # Fetch normal itch.io owned games.
        # Fetch itch.io bundle games.
        # Deduplicate itch.io records.
        # Normalize all source records.
        # Authenticate with VideoGameTrackarr.
        # Resolve games to IGDB records.
        # Import games and library entries into VideoGameTrackarr.
        pass

class Tests:
    def test_backlogia_login(config_path: str) -> int:
        try:
            config = load_config(config_path)

            backlogia_config = config["backlogia"]
            trackarr_config = config["trackarr"]

            importer = LibraryImporter(
                backlogia_url=backlogia_config["url"],
                trackarr_url=trackarr_config["url"],
            )

            importer.login_to_backlogia(
                username=backlogia_config["username"],
                password=backlogia_config["password"],
            )

            cookie_names = sorted(
                cookie.name
                for cookie in importer.backlogia_session.cookies
            )

            print("Backlogia login succeeded.")
            print(f"Received cookie names: {', '.join(cookie_names)}")

            return 0

        except KeyError as exc:
            print(f"Configuration is missing key: {exc}", file=sys.stderr)
            return 2

        except (OSError, json.JSONDecodeError) as exc:
            print(f"Could not read configuration: {exc}", file=sys.stderr)
            return 2

        except RuntimeError as exc:
            print(f"Backlogia login test failed: {exc}", file=sys.stderr)
            return 1


def load_config(path: str = "config.json") -> dict:
    with Path(path).open("r", encoding="utf-8") as file:
        return json.load(file)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Import owned games into VideoGameTrackarr"
    )
    parser.add_argument(
        "--test",
        choices=("backlogia-login",),
        help="Run a live integration self-test",
    )
    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to the configuration file",
    )

    args = parser.parse_args()

    if args.test == "backlogia-login":
        return Tests.test_backlogia_login(args.config)

    parser.error("A normal import command has not been implemented yet")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
