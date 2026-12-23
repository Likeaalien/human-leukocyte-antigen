import sys
import get_api
import formulas

COUNTRY_COUNT = 2
COUNTRY_DATA = []

print("=" * 50)
print("             HLA POPULATION ANALYZER")
print("                  Version 1.0")
print("=" * 50)

for i in range(COUNTRY_COUNT):
    while True:
        country_input = input("\nEnter country name (Ctrl+C to exit): ").strip()
        populations = get_api.load_populations(country_input)

        if populations:
            break

        print("\n[ERROR] Country not found. Please try again.")

    print("\nAvailable populations:")
    print("-" * 50)

    for n, p in enumerate(populations):
        print(f" [{n}] {p['name']:<20} Sample size: {p['n']}")

    print("-" * 50)

    while True:
        try:
            array_input = int(input("\nSelect population index: "))

            if 0 <= array_input < len(populations):
                break

            print("[ERROR] Invalid index. Please try again.")

        except ValueError:
            print("[ERROR] Please enter a valid number.")

    population_name = get_api.reconstruct_url_country(
        country_input,
        populations[array_input]
    )

    print("\nRetrieving HLA allele frequencies...")

    allele_frequencies = get_api.fetch_allele_frequencies(
        country_input,
        population_name
    )

    if not allele_frequencies:
        print("[ERROR] Failed to retrieve population data.")
        sys.exit(1)

    parsed_data = get_api.parse_allele_frequencies(allele_frequencies)

    print("\nHLA ALLELE FREQUENCIES")
    print("-" * 50)
    print(f"{'ALLELE':<20} {'FREQUENCY':>15}")
    print("-" * 50)

    COUNTRY_DATA.append({})
    for allele, frequency in parsed_data.items():
        for locus, prefixes in formulas.HLA_LOCI.items():
            if allele.startswith(prefixes):
                COUNTRY_DATA[i].setdefault(locus, {})[allele] = frequency
                break

        print(f"{allele:<20} {frequency:>15}")

    print("-" * 50)
    print("[SUCCESS] Population data retrieved successfully.")
print("==================================================================================")

result = formulas.prepare_allele_vectors(COUNTRY_DATA[0], COUNTRY_DATA[1])

print("\n" + "=" * 50)
print("               ANALYSIS COMPLETED")
print("=" * 50)

if result is not None:
    cosine_similarity, bray_curtis_dissimilarity, jensen_shannon_divergence = result

    print(f"Cosine Similarity: {cosine_similarity:.4f} ({cosine_similarity * 100:.2f}%)")
    print(f"Bray-Curtis Similarity: {bray_curtis_dissimilarity:.4f} ({bray_curtis_dissimilarity * 100:.2f}%)")
    print(f"Bray-Curtis Dissimilarity :{1 - bray_curtis_dissimilarity:.4f} ({(1 - bray_curtis_dissimilarity) * 100:.2f}%)")
    print(f"Jensen-Shannon Divergence: {jensen_shannon_divergence:.4f} ({jensen_shannon_divergence * 100:.2f}%)")
else:
    print("Not enough shared HLA loci for comparison.")

print("=" * 50)