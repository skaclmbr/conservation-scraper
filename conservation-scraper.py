# Python web scraper for conservation mapping
from usp.tree import sitemap_tree_for_homepage



def main():
    tree = sitemap_tree_for_homepage('https://nabci-us.org/')

    for page in tree.all_pages():
        print(page.url)



if __name__ == "__main__":
    main()