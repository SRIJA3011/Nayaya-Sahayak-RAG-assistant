"""
Unit tests for the deterministic query classifier in src/query_engine.py.
Run with: python -m pytest tests/test_query_classification.py -v
"""
import pytest
from src.query_engine import classify_query


class TestConstitutionArticleLookup:
    def test_article_number_explicit(self):
        assert classify_query("What is Article 21?") == "constitution_article_lookup"

    def test_article_number_lowercase(self):
        assert classify_query("article 14 equality") == "constitution_article_lookup"

    def test_article_with_context(self):
        assert classify_query("Explain Article 19 in simple terms") == "constitution_article_lookup"

    def test_constitution_article_prefix(self):
        assert classify_query("Constitution Article 21A right to education") == "constitution_article_lookup"


class TestBNSSectionLookup:
    def test_section_number_explicit(self):
        assert classify_query("What is BNS Section 303?") == "bns_section_lookup"

    def test_bns_prefix_no_number(self):
        # Has BNS prefix — treated as bns_section_lookup
        assert classify_query("BNS provisions on theft") == "bns_section_lookup"

    def test_section_keyword_number(self):
        assert classify_query("Section 90 of BNS") == "bns_section_lookup"

    def test_sec_abbreviation(self):
        assert classify_query("Sec. 302 punishment") == "bns_section_lookup"


class TestConstitutionConceptSearch:
    def test_freedom_of_speech(self):
        assert classify_query("Which article gives freedom of speech?") == "constitution_concept_search"

    def test_equality(self):
        # "equality" hits constitution keywords more than BNS
        result = classify_query("Which article protects equality?")
        assert result in ("constitution_concept_search", "general_legal_search")

    def test_right_to_life(self):
        assert classify_query("What article protects right to life?") == "constitution_concept_search"


class TestBNSConceptSearch:
    def test_theft_concept(self):
        assert classify_query("Which section deals with theft?") == "bns_concept_search"

    def test_murder_concept(self):
        assert classify_query("What section covers murder?") == "bns_concept_search"

    def test_rape_concept(self):
        assert classify_query("Which section deals with rape?") == "bns_concept_search"

    def test_robbery_concept(self):
        assert classify_query("What is the section for robbery?") == "bns_concept_search"


class TestComparison:
    def test_difference_query(self):
        assert classify_query("What is the difference between theft and robbery?") == "comparison"

    def test_compare_query(self):
        assert classify_query("Compare Article 14 and Article 21") == "comparison"


class TestExplanation:
    def test_explain_article(self):
        # Has "explain" keyword — returns explanation
        assert classify_query("Explain Article 21 in simple language") == "explanation"

    def test_what_does_mean(self):
        assert classify_query("What does Article 19 mean?") == "explanation"


class TestGeneralSearch:
    def test_unrelated_question(self):
        result = classify_query("What is the weather today?")
        assert result == "general_legal_search"

    def test_vague_legal_question(self):
        result = classify_query("Tell me about Indian law")
        assert result == "general_legal_search"
