import json
from hypothesis import given, settings
from hypothesis import strategies as st

from src.nosql import FIELD_ORDER, format_catalog, parse_catalog

_values_strategy = st.fixed_dictionaries(
    {
        "product_id": st.one_of(
            st.integers(min_value=1, max_value=10**6),
            st.integers(min_value=1, max_value=10**6).map(str),
        ),
        "category": st.text(min_size=1, max_size=20),
        "brand": st.text(min_size=1, max_size=20),
        "price": st.one_of(
            st.floats(
                min_value=0.0,
                max_value=10**5,
                allow_nan=False,
                allow_infinity=False,
            ),
            st.integers(min_value=0, max_value=10**5),
        ),
        "title": st.text(min_size=1, max_size=40),
    }
)


@st.composite
def shuffled_product_strategy(draw):
    vals = draw(_values_strategy)
    order = draw(st.permutations(FIELD_ORDER))
    return {key: vals[key] for key in order}


@given(st.lists(shuffled_product_strategy(), min_size=1, max_size=15))
@settings(max_examples=50)
def test_nosql_round_trip_tipos_e_ordem_chaves(items):
    raw_json = json.dumps(items, ensure_ascii=False)
    first_parse = parse_catalog(raw_json)

    for doc in first_parse:
        assert isinstance(doc["product_id"], int)
        assert isinstance(doc["price"], float)
        assert list(doc.keys())[: len(FIELD_ORDER)] == FIELD_ORDER

    printed = format_catalog(first_parse)
    second_parse = parse_catalog(printed)

    assert second_parse == first_parse
    for doc in second_parse:
        assert list(doc.keys())[: len(FIELD_ORDER)] == FIELD_ORDER