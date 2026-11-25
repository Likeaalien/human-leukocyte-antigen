from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
import pycountry
import json

CONST_EMPTY_POPULATION = "NONAME"
json_populations = {}

hla_path = "local-db/hla_info.json"

# Extracts the country name from the given option
def get_country_from_string(text):
    countries = [country.name for country in pycountry.countries]
    countries.extend([
        'Azores',
        'Bolivia',
        'Borneo',
        'Cape Verde',
        'Cretan Islanders',
        'Czech Republic',
        'England',
        'Gaza',
        'Iran',
        'Ivory Coast',
        'Kosovo',
        'Macedonia',
        'Madeira',
        'Russia',
        'Sao Tome Island',
        'Scotland',
        'South Korea',
        'Tanzania',
        'Taiwan',
        'Turkey',
        'Trinidad',
        'USA',
        'Venezuela',
        'Vietnam',
        'Wales',
        'Western Samoa'])
    
    for country in countries:
        if text.lower().startswith(country.lower()):
            return country

    return None

# Compare spacing between two strings and identify mismatches in their positions and lengths
def find_spacing_mismatches(option, reverse_option):
    n = len(option)
    
    result = []
    
    i = 0
    j = 0
    while i < n:
        if option[i] == reverse_option[j]:
            i += 1
            j += 1
            continue
        if option[i] == ' ':
            tmp_before = i

            while option[i] == ' ':
                i += 1
                
            result.append(('+', tmp_before, i - tmp_before))
        if reverse_option[j] == ' ':
            tmp_before = j
            
            while reverse_option[j] == ' ':
                j += 1

            result.append(('-', tmp_before, j - tmp_before))

    return result

# Append a parsed population to the json_populations dictionary
def json_prepare_population(country, population, n_value, array_of_reworks):
    # Check whether the country exists in the dictionary, create it if it does not
    if country not in json_populations:
        json_populations[country] = {
            "populations": []
        }

    # Append the population name, sample size, and any spacing mismatches to the country's populations list
    if len(array_of_reworks) == 0:
        json_populations[country]["populations"].append({
            "name" : CONST_EMPTY_POPULATION if population == "" else population,
            "n" : n_value
        })
    else:
        json_populations[country]["populations"].append({
            "name" : CONST_EMPTY_POPULATION if population == "" else population,
            "n" : n_value,
            "spacing_mismatches" : array_of_reworks
        })

# Extracts the population sample value, including parentheses, from the given option
def get_population_sample_value_from_string(text):
    return "(" + text.rsplit("(", 1)[1]

# Parses the given option and returns a tuple in the format (country, population_name, population_sample)
def parse_option(text):
    # (1st part) Extract the country name
    country = get_country_from_string(text)

    # (3rd part) Extract the population sample value
    population_sample = get_population_sample_value_from_string(text)
    n_value = "".join(character for character in population_sample if character.isdigit())

    # (2nd part) Extract the population name by removing the country name and population sample from the original text
    population = text.removeprefix(country).removesuffix(population_sample).strip()
   
    return (country, population, n_value)

# Populate the local-db directory with country population data in JSON format
def get_populations():
    url = "https://www.allelefrequencies.net/hla/classical-allele-frequency-search/"

    options = Options()
    options.binary_location = (
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"
    )

    # Create an instance of the browser
    driver = webdriver.Chrome(options=options)

    try:
        # Open a file to write the populations to
        file = open(hla_path, "w", encoding="utf-8")

        # Navigate the browser to the URL
        driver.get(url)

        # Wait for the population options to load
        WebDriverWait(driver, 30).until(
            lambda d:
                len(d.find_elements(By.CSS_SELECTOR, "#population option"))
            > 1 )

        # Parse the page source
        parsed_page = BeautifulSoup(driver.page_source, "html.parser")

        # Get a specific element from the parsed page
        table = parsed_page.select_one("#population")

        # Select each population option one by one
        for element in table.select("option"):
            original_option = element.get_text(strip = True)
            if (original_option == "All"):
                continue
          
            # Step 1: Parse the selected option
            (country, population, n_value) = parse_option(original_option)

            if population == "":
                reconstructed_string = country + " " + get_population_sample_value_from_string(original_option)
            else:
                reconstructed_string = country + " " + population + " " + get_population_sample_value_from_string(original_option)

            array_of_reworks = find_spacing_mismatches(original_option, reconstructed_string)

            # Step 2: Append the parsed population to the dictionary
            json_prepare_population(country, population, n_value, array_of_reworks)

    # Handle errors that occur when opening or writing to the file
    except OSError as e:
        print(f"Error while opening file: {e}")

    # Handle errors that occur when the page fails to load within the specified time
    except TimeoutException as e:
        print(f"Error while crawling: {e}")

    # Handle any other unexpected errors
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    finally:
        # Close the browser instance
        driver.quit()

        # Write the formatted JSON string to the file without ANSI escape codes
        file.write(json.dumps(json_populations, indent=4))
