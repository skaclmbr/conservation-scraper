
import requests
from bs4 import BeautifulSoup
from usp.tree import sitemap_tree_for_homepage
from urllib.parse import urlparse
import datetime
import json

header = {"User-Agent" : "Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36"}
base_url_exclude = [
    "google.com",
    "twitter.com",
    "facebook.com",
    "surveymonkey.com",
    "qualtrics.com"
]

class Url():
    def __init__(self, url, home_url = ""):
        self.url = url.strip()
        self.base_url = ""
        self.home_url = home_url
        self.internal = False
        self.type = "http"
        self.target_type = "html"
        self.target_name = ""
        # self.url_parts = {}
        self.scheme = ""
        self.netloc = ""
        self.tld = ""
        self.sld = ""
        self.subdomain = ""
        self.path = ""
        self.path_list = []
        self.query = "",
        self.fragment = ""

        # self.get_base_url()
        self.parse_url()


    # def get_base_url(self):
    #     base_url = ""
    #     if len(self.url) > 0:
    #         try:
    #             base_url = self.url.split("/")[2]
    #             base_url = base_url.split(".")
    #             base_url = ".".join(base_url[-2:])
    #         except:
    #             base_url = self.url
    #     self.base_url = base_url

    def parse_url(self):
        if len(self.url) > 0:

            url_parts = urlparse(self.url)

            # scheme
            if url_parts.scheme == "":
                url_parts = urlparse("https://" + self.url)
                self.scheme = ""
            
            self.type = url_parts.scheme
            self.scheme = url_parts.scheme

            # network location
            netloc = url_parts.netloc
            self.netloc = netloc
            
            netloc_parts = netloc.split(".")
            if len(netloc_parts) > 0: 
                self.tld = netloc_parts[-1].strip()

            if len(netloc_parts) > 1: 
                self.sld = netloc_parts[-2].strip()

            if len(netloc_parts) > 2:
                self.subdomain = ".".join(netloc_parts[:-2]).strip()

            self.base_url = ".".join([
                self.sld,
                self.tld
            ])

            if self.base_url == self.home_url:
                self.internal = True
            
            # path
            # split path into list
            path = url_parts.path
            self.path = path
            path_list = []
            for i in path.split("/"):
                if len(i) > 0:
                    path_list.append(i)
            self.path_list = path_list

            # type, internal
            if self.url.startswith("#"):
                self.scheme = "anchor"
                self.type = "anchor"
                self.internal = True
            elif self.url.startswith("/"):
                self.scheme = "relative"
                self.type = "relative"
                self.internal = True
                self.base_url = self.home_url
            elif url_parts.scheme == "mailto":
                self.type = "email"
                self.target_type = "email"
                self.base_url = url_parts.path

            # query
            self.query = url_parts.query
            # fragment
            self.fragment = url_parts.fragment



            # url_parts["scheme"] = self.url.split(":")[0]

            # url_parts = urlparse(self.url)
            # url_path = url_parts.path.split("/")

            # if self.url[0] == "#":
            #     self.type = "anchor"
            #     self.internal = True
            # elif self.url.startswith("http"):
            #     last_element = url_path[-1]
            #     if len(last_element) > 0:
            #         if (not (last_element.endswith(".htm")) and
            #             not (last_element.endswith(".html"))):
            #             self.type = "file"
            #             self.target_type = last_element.split(".")[-1]
            #             self.target_name = last_element
            #     else:
            #         self.target_type = "html"
            # elif self.url.startswith("mailto"):
            # elif self.url.startswith("/"):
            #     self.type = "relative"
            #     self.internal = True
            # else:
            #     self.type = "unknown"

class Page(Url):
    def __init__(self, url, home_url = ""):
        super().__init__(url, home_url)
        self.title = ""
        self.update_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.soup = None
        self.description = ""
        self.meta = {}
        self.external_links = set()
        self.internal_links = []
        self.emails = []
        self.files = []
        self.parse_url()
        self.get_soup()
        self.get_attr()
        self.extract_links()
    
    def parse_url(self):
        # not passing home url (used to determine internal/external)
        # only called from Website, assumed to be an internal page
        self_url = Url(self.url)
        self.base_url = self_url.base_url
        self.type = self_url.type

    def get_attr(self):
        self.title = self.soup.title.string
        for meta in self.soup.find_all('meta', attrs={'name':True}):
            self.meta[meta['name']] = meta['content']
            if ('description' in meta['name'] and
                len(meta['content']) > len(self.description)
                ):
                    self.description = meta['content']


    def get_soup(self):
        response = requests.get(self.url, headers = header)
        if response.status_code == 200:
            self.soup = BeautifulSoup(response.content, 'html.parser')
        else:
            print(f"Failed to retrieve {self.url}")
            print(response)
    
    def extract_links(self):
        if self.soup is None: self.get_soup()

        if self.soup is not None:
            internal_links = set()
            emails = set()
            files = set()
            for link in self.soup.find_all('a', href=True):
                # if not(any(ext in link["href"] for ext in base_url_exclude)):
                curr_url = Url(
                    link["href"].replace("https://plus.google.com/share?",""),
                    self.home_url
                    )
                if curr_url.type == "email":
                    emails.add(curr_url.base_url)
                elif curr_url.type == "file":
                    files.add(curr_url.target_name)
                else:
                    if curr_url.internal:
                        if curr_url.url not in internal_links:
                            internal_links.add(curr_url.url)
                            self.internal_links.append({link["href"]:curr_url.url})
                    else:
                        # external_links.add({link["href"]:curr_url})
                        self.external_links.add(curr_url.url)
                        # if (curr_url.url not in external_links and
                        #     curr_url.base_url not in base_url_exclude
                        #     ):
                        #     self.external_links.append({link["href"]:curr_url.url})

            # self.internal_links = list(internal_links)
            # self.external_links = list(external_links)  
            self.emails = list(emails)  
            self.files = list(files)  
        else:
            print("No soup available to extract links.")
            return []

class Website():
    def __init__(self, url, name):
        self.url = url
        self.update_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.home_url = ""
        self.name = name
        self.title = ""
        self.description = ""
        self.external_links = []
        self.emails = []
        self.files = []
        self.pages = []
        self.get_home_url()
        self.get_pages()

    def get_home_url(self):
        if len(self.url) > 0:
            home_url = Page(self.url)
            self.home_url = home_url.base_url
            self.title = home_url.title
            self.description = home_url.description

    def get_pages(self):
        tree = sitemap_tree_for_homepage(self.url)
        
        page_count = 1
        all_external_links = set()
        all_files = []
        all_emails = []
        for page in tree.all_pages():
            # print(page.to_dict())
            curr_page = Page(page.url, self.home_url)
            self.pages.append(
                {curr_page.url : {
                    # "external": list(curr_page.external_links),
                    # "internal": list(curr_page.internal_links),
                    # "external": curr_page.external_links,
                    # "internal": curr_page.internal_links,
                    "emails": list(curr_page.emails),
                    "files": list(curr_page.files)
                    }
                }
            )
            all_external_links = all_external_links | curr_page.external_links
            all_files.extend(curr_page.files)
            all_emails.extend(curr_page.emails)
            
            page_count += 1
            if page_count > 20:
                break
        self.external_links = list(set(all_external_links))
        # self.external_links = list(set(all_external_links))
        self.files = list(set(all_files))
        self.emails = list(set(all_emails))
