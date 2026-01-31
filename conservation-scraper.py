# Python web scraper for conservation mapping
from webernet_parser import Url, Page, Website
from pymongo.mongo_client import MongoClient
import certifi
import json

from db_config import URI
nl = "\n"
## CONNECTION TO MONGODB
connString = (URI)

client = MongoClient(connString, tlsCAFile=certifi.where())
db = client["conservation-connections"]
db_links = db.web_links
db_sites = db.sites


## TESTING
testjson = open("test.json", "w", encoding="utf-8-sig")
testtxt = open("test.txt", "w", encoding="utf-8-sig")
## END TESTING

def main():
    # url_string = "https://nabci-us.org/national-bird-conservation-social-science-coordinator-hired/"
    # # test_url = Url(url_string)
    # # print(json.dumps(test_url.__dict__, indent=2))
    
    # page = Page(url_string)
    # print(page.__dict__)
    # print(page.internal_links)
    # print(page.external_links)

    # exit()

    sites = [
        # ("https://abcbirds.org/", "american-bird-conservancy"),
        ("https://partnersinflight.org", "partners-in-flight"),
        # ("https://ncwildlife.gov", "north-carolina-wildlife-resources-commission"),
        # ("https://nabci-us.org/", "us-north-american-bird-conservation-initiative")
    ]
    json_collector = []
    for site in sites:
        print("searching", site[0])
        curr_site = Website(site[0], site[1])
        json_collector.append(curr_site.__dict__)

        # create/update record in mongodb
        site_record = {
            # u"_id": site[0],
            "name": site[1],
            "title" : curr_site.title,
            "description" : curr_site.description,
            "url": site[0],
            "external_links": curr_site.external_links,
            "emails": curr_site.emails,
            "files": curr_site.files
        }

        q = {"url": site_record["url"]}
        
        response = db_sites.update_one(q, {"$set": site_record}, upsert=True)
        print(response.raw_result)
        print("finished", site[0], nl)


    testjson.write(json.dumps(json_collector, indent=2))


if __name__ == "__main__":
    main()