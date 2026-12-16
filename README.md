TODO:
- Crawl the `page source` without using a driver.
- Optimize country parsing with `pycountry.countries`, for example by using double pointers.
- Handle errors while parsing option.
- Add error handling using try/except blocks.
- Convert inner dictionary keys from strings to integers, e.g. {'A': {'A*01': 0.14257}} → {'A': {1: 0.14257}}.