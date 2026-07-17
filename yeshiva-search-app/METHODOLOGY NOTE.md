METHODOLOGY NOTE


Yeshiva Funding & Property Explorer
Dagmar Rothschild
07/17/2026
Live interface: https://yeshiva-mpyg.onrender.com/


1. WHAT THIS STORY IS ABOUT
This project aims to bring transparency to the flow of New York State funding into nine Brooklyn yeshivas identified to be noncompliant with state educational requirements. The interface is not limited to funding alone; it is also intended to connect public expenditure with property ownership patterns within the same ecosystem. The application is designed to help users understand how taxpayer funds move through safety and compliance programs and how those same institutions maintain a property footprint within New York City.

The story is grounded in the context of New York State law governing nonpublic schools, which requires that religious schools provide secular instruction in core subjects such as Math, English, and Science. The institutions included in this analysis are drawn from a cohort of yeshivas whose secular instruction practices were found to be noncompliant with state law governing secular education. By making funding and property data discoverable through an interactive web application, this project aims to illustrate the structural conditions that enable continued operation despite regulatory concerns and constraints.


2. WHAT DATA WAS USED
Primary dataset(s):
— A 1,600-page FOIL package of Nonpublic School Security Equipment (NPSE) funding records and additional testing or compliance-related funding transfers from the New York State Department of Education, acquired 03/25/2026. The FOIL package served as the primary source of transaction data and was scraped in PDF form.
— ACRIS property records obtained from the New York City Department of Finance, accessed 07/06/2026. These records were assembled into a property dataset reflecting ownership and recorded documents tied to the nine institutions.

Supporting datasets and internal references:
— An institutional reference list of nine Brooklyn yeshivas, including names, addresses, and identifier mappings used for extraction and matching.

Data context:
— The FOIL package contains records of public grants distributed through the Nonpublic School Security Equipment (NPSE) program and similar state funding channels.
— ACRIS records are public land-record filings that show property ownership, deeds, and mortgages for individual land parcels.


3. HOW THE DATA WAS ANALYSED
(a) Data acquisition and sourcing
The project begins with document retrieval from two public sources.

(b) Data extraction and transformation
The FOIL data source was processed using Python, specifically the `pdfplumber` library, to extract text and table content from the PDF. The parsing strategy combined table extraction with line-by-line text analysis to maximize the number of identifiable transactions.

The extraction logic took the following form:
— Identify rows and text lines that reference one of the nine target yeshivas.
— Use keyword matching on institution names and location keywords to associate a transaction with the applicable school.
— Extract dollar amounts using regular expressions capable of capturing common U.S. currency formats such as `$1,234.56` or `$2500`.
— Extract dates when present using patterns for MM/DD/YYYY, YYYY-MM-DD, and month name-formatted dates.
— Build structured transaction records containing institution ID, amount, date, description, and funding type.

Institution matching was done through a table of name variants and location cues. For example, records mentioning “BNEI SHIMON”, “SOPRON”, or “YESODE HATORAH” were mapped to their respective yeshiva identifiers. This approach helps reconcile inconsistent naming conventions across the large FOIL package.

(c) Data cleaning and validation
The extracted FOIL records were validated and went through a deduplication process before loading. The project checks for duplicate transactions based on institution, amount, and date. For example, if two or more records matched the same transaction key, the duplicate entries were discarded to limit overcounting.

Date values without an identifiable format were preserved as “Unknown” but still included in the dataset if the institution and amount could be determined. This aims to preserve the funding amount while acknowledging incomplete data.

ACRIS property data was imported and analyzed through a separate script that loads property records into the database. The records were chosen to reflect ownership and document types associated with the nine schools.

(d) Data loading and database schema
A local SQLite database named `yeshiva_funding.db` serves as the project’s analytical backbone. The database schema includes the following tables:
— `yeshivas`: institutional reference table with ID, name, and address.
— `foil_transactions`: transaction table containing FOIL funding records, including amount, date, description, and funding type.
— `properties`: ACRIS-inspired property table containing property IDs, addresses, recorded dates, document types, and applicable institution.

The `init_db.py` script initializes the schema and inserts the nine yeshiva records with their addresses. The `extract_foil_data.py` script loads FOIL transactions, and `load_property_data.py` populates the property table.

(e) App development and user-facing analysis
The Flask application is built around the structured database and presents the data through several interactive components. Key elements include:
— A searchable homepage that allows users to query institutions by name or address.
— Summary statistic cards that show the total number of institutions, funding transactions, property records, and funding amounts. 
— Charts that visualize funding distributions by institution and by funding type.
— Detail pages for each yeshiva that display institution information, summary statistic vizualizations, and lists of transactions and properties.

All filtering is performed in the `/api/search` endpoint, and all analytic totals are computed from database aggregates to ensure consistency.

(g) Quality checks and reproducibility
To support reproducibility, the project includes explicit scripts for database initialization and data loading. The codebase documents the extraction and loading process, enabling another researcher to reconstruct the database from the original FOIL package and the property records if the raw source files are available.


4. KEY FINDINGS
1. The dataset contains 380 FOIL funding transactions tied to the nine targeted Brooklyn yeshivas, with a cumulative total of $1,157,510.00. 
2. The property record dataset includes 19 ACRIS entries that are linked to the same cohort of institutions. This demonstrates a distinct real estate footprint underlying the selected schools.
3. Funding is unevenly distributed across institutions. The highest total funding amount is associated with BOBOVER YESHIVA BNEI ZION ($454,245.00), while the most individual transactions are attributed to YESHIVA YESODE HATORAH (114 transactions). This suggests variation in both the frequency and the size of grant activity across the institutions.
4. Each institution has a substantive number of transactions, reinforcing the story’s emphasis on systemic financial relationships.e.
5. The project’s combined view of funding and property data highlights a structural connection between public state funds and property-related assets among these institutions. It aims to demonstrate how a single analytical framework can connect different types of public records.


5. LIMITATIONS
— Source completeness: The ACRIS property dataset was loaded from sample records and may not include every property held by the institutions. The app therefore reflects a representative rather than exhaustive property inventory.
— Extraction accuracy: The FOIL extraction process depends on keyword matching and text pattern recognition. If a transaction line does not contain a recognizable institutional keyword or if a funding amount is presented in an unexpected format, that transaction may be omitted.
— Context limitations: The project does not independently verify whether each transaction was legally authorized, nor does it adjudicate the institutions’ compliance with educational law, as this has already been done. It reports on funding and property patterns, not on legal outcomes.
— Temporal uncertainty: Some extracted dates are preserved as “Unknown” when the source text is incomplete. This limits the ability to analyze funding trends over time with precision.
— Selection bias: The analysis is intentionally scoped to nine specific Brooklyn yeshivas. It is not a comprehensive survey of all nonpublic schools in New York City or New York State or even all Yeshivas found to be noncompliant with NY State law. These Yeshivas were chosen because they were the ones I had the financial data for.

6. CODE AND DATA
The analysis, data extraction, and user interface are implemented in Python and Flask. The codebase includes the following key files:
— `app.py`: the Flask application that serves the web interface and API endpoints.
— `init_db.py`: database initialization script for creating schema and populating the institutional reference table.
— `extract_foil_data.py`: FOIL PDF extraction script that parses state funding records and loads them into the `foil_transactions` table.
— `load_property_data.py`: script that loads curated ACRIS-style property records into the `properties` table.
— `load_enhanced_foil_data.py`: supplemental data-generation script for extended funding categories and test data.
— `templates/`: HTML templates used by the Flask app, including the homepage and detail page.
— `static/`: JavaScript and CSS assets used to render charts, search controls, and summary statistics.

Where possible, the data is anchored to the original public records. The app is intended as a reproducible workflow: an analyst with access to the same FOIL package and ACRIS records should be able to follow the extraction and loading commands to recreate the database.

Data management and reproducibility notes:
— The SQLite database `yeshiva_funding.db` is the central analytic artifact.
— Data is normalized into separate tables for institutions, transactions, and properties to allow consistent aggregation and filtering.
— The project combines automated extraction and manual curation, especially for the property records, which means the exact dataset is the result of both script-driven and researcher-driven data preparation.


7. ANALYSES AND FINDINGS
This project relied primarily on descriptive and comparative analysis rather than inferential statistics, since the goal was to make an existing public record legible and searchable rather than to test a hypothesis.

Methods of analysis:
— Descriptive aggregation: sums, counts, and averages of funding transactions per institution and per funding type, computed directly from database aggregates (e.g., total funding, transaction counts, per-institution totals).
— Comparative analysis: ranking institutions against one another by total dollar amount and by transaction frequency, to surface which schools received the most funding and which had the most frequent (but not necessarily largest) transactions.
— Cross-referential analysis: joining the funding dataset against the ACRIS property dataset by institution, to see whether patterns of public funding co-occur with a documented property footprint (ownership, deeds, mortgages) for the same institutions.
— Entity resolution: keyword- and location-based matching to reconcile inconsistent naming conventions in the FOIL text against a fixed list of nine institutions, which was a precondition for any of the above analysis being possible.

Levels of analysis:
— Transaction level: individual funding line items, each with an amount, date, description, and funding type.
— Institution level: transactions and properties rolled up per yeshiva, which is the primary unit of comparison in the app.
— Program/funding-type level: transactions grouped by the type of funding channel (e.g., NPSE security equipment vs. other compliance-related transfers).
— System level: the combined funding-and-property view across all nine institutions, which is where the project's broader argument about structural conditions is made, rather than at the level of any single transaction or institution.

This layered approach means a finding at one level (e.g., an institution has 114 transactions) does not by itself support a claim at another level (e.g., that this indicates a systemic pattern) without also considering how that institution compares to the other eight and whether a property record co-occurs.


8. CONCLUSION
What we know now: The nine institutions in this cohort received atleast $1,157,510.00 across 380 identifiable FOIL-sourced transactions, and 19 ACRIS property records tie a subset of those same institutions to a documented real estate footprint. Funding is unevenly distributed both in total dollar amount and in transaction frequency, and the institution with the largest funding total is not the same institution with the most individual transactions — indicating that dollar volume and transaction frequency are separate signals worth tracking independently.

What is new here is not the underlying public records themselves — the FOIL package and ACRIS filings were already public — but the act of structuring them into a single, searchable, cross-referenced dataset. Prior to this project, connecting a given yeshiva's state funding history to its property holdings would have required manually reading a 1,600-page PDF alongside separate ACRIS lookups. This project's contribution is making that connection queryable rather than establishing a new legal or financial fact.

What we do not yet know: whether the funding-property relationship holds across a broader set of noncompliant yeshivas, whether the patterns seen in these nine institutions are representative or unusual, and whether specific properties were acquired or encumbered in a way that is causally connected to state funding (this project reports co-occurrence, not causation).

Next steps to know more:
— Expand institutional coverage beyond the current nine yeshivas to other Brooklyn and New York yeshivas/private schools found noncompliant, which requires filing additional FOIL requests to the New York State Department of Education, since the current dataset is limited to the institutions covered by the FOIL package already in hand.
— Link full deed and property documents (not just ACRIS summary records) for each institution, to move from "a property record exists" to "here is the actual instrument and its terms."
— Improve searchability of the app itself (more flexible query matching, filtering by date range/funding type/property type) so the underlying data is easier to interrogate as more institutions are added.
— Enhance the FOIL scraping pipeline (more robust table/text extraction, broader keyword and name-variant matching, better date parsing) so that expanding to new FOIL packages does not require re-deriving the extraction logic from scratch, and so that fewer transactions are dropped for lacking a recognizable format.

