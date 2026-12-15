import json
from rich import print
from datetime import date

if __name__ != "__main__":
    from website.api.connect_db import connect_to_database

ALL_TABLES: tuple = ("pornhub", "xvideos", "xhamster")
LIMIT_TAGS: int = 20

""" API endpoint -> /api/data/recent-data/?date=YYYY-mm-dd """


class API_RecentData:
    def __init__(self, site: str, iso_date: date) -> None:
        self.iso_date: date = iso_date
        self.conn = connect_to_database()
        self.cursor = self.conn.cursor()
        self.execute_query(site)
        self.tags()

    def execute_query(self, site: str) -> None:
        "Execute SQL command"
        query: str = f"SELECT * FROM {site} WHERE date = '{self.iso_date}';"

        self.cursor.execute(query)
        self.query_response: list = self.cursor.fetchall()
        # print(self.query_response)
        self.conn.close()

    def tags(self) -> None:
        "tags manipulation"

        all_tags: list = self.all_tags_in_one_list(self.query_response)
        self.most_tags(all_tags)

    def all_tags_in_one_list(self, query_response: list) -> list:
        "Get every tags from sql query into an unique list"

        tags_list: list = []

        for element in query_response:
            to_list: list = json.loads(element[4])
            for tag in to_list:
                tags_list.append(tag)

        return tags_list

    def most_tags(self, all_tags: list) -> None:
        "Get most reccurent tags"

        data_dict: dict = {}
        # Index at 1 by default
        for tag in all_tags:
            if tag not in data_dict.keys():
                data_dict.update({tag: 1})
            else:
                data_dict.update({tag: data_dict[tag] + 1})

        data_dict: dict = dict(
            sorted(data_dict.items(), key=lambda x: x[1], reverse=True)
        )
        # data_dict = self.sanitize_tags(data_dict)

        count: int = 0
        self.most_recurrent_tags: dict = {}  # Contain 5-10 tags
        for tag in data_dict.items():
            self.most_recurrent_tags.update({tag[0]: tag[1]})
            count += 1
            if count == LIMIT_TAGS:
                break

        # print(most_recurrent_tags)

    def get_most_tags(self):
        "Return the most reccurent tags"

        return self.most_recurrent_tags


if __name__ == "__main__":
    from connect_db import connect_to_database
