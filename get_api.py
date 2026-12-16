import crawler
import os
import json
import requests

# Retrieves population data from a JSON file for the specified country
def load_populations(country_name):
    if not os.path.exists(crawler.hla_path):
        crawler.get_populations()

    with open(crawler.hla_path, "r", encoding="utf-8") as file:
        api_from_file = json.load(file)

    if api_from_file.get(country_name) is None:
        return []

    return api_from_file.get(country_name)["populations"]

# Constructs the population parameter for the API request
def reconstruct_url_country(country_name, population):
    poplatuion_original = population["name"]
    if poplatuion_original == "NONAME":
        poplatuion_reconstructed = country_name
    else:
        poplatuion_reconstructed = country_name + " " + poplatuion_original

    poplatuion_reconstructed = postprocess_url(poplatuion_reconstructed, population)

    return poplatuion_reconstructed

# Applies spacing corrections to the API request parameter
def postprocess_url(api_value, population):
    if not "spacing_mismatches" in population:
        return api_value

    api_value_convert = list(api_value)

    for rework in population["spacing_mismatches"]:
        if rework[0] == "-":
           api_value_convert.pop(rework[1])
        if rework[0] == "+":
           api_value_convert.insert(rework[1], " ")

    api_value = "".join(api_value_convert)

    return api_value

# Sends a request to retrieve HLA allele frequency data for the specified country and population
def fetch_allele_frequencies(country_name, population_name):
    allele_frequency_endpoint = "https://www.allelefrequencies.net/api/hla/allele-frequencies/search"

    params = {
        "country": country_name,
        "population": population_name,
        "currentPage": 1
    }

    all_items = []

    try:
        while True:
            prepared_request = requests.Request(
                "GET",
                allele_frequency_endpoint,
                params=params
            ).prepare()

            data = requests.get(prepared_request.url).json()

            all_items.extend(data["content"])

            if data["currentPage"] >= data["totalPages"]:
                break

            params["currentPage"] = data["currentPage"] + 1

        return all_items

    except Exception as e:
        print(f"Error while preparing request: {e}")

# Parses allele frequency data and stores it in a dictionary
def parse_allele_frequencies(allele_frequencies):
    result = {}

    for item in allele_frequencies:
        result[item["allele"]] = item["geneFrequency"]

    return result