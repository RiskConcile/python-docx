"""Test suite for the docx.oxml.styles module."""

from typing import cast

import pytest

from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml.styles import CT_Styles

from ..unitutil.cxml import element, xml


class DescribeCT_Styles:
    @pytest.mark.parametrize(
        ("style_id", "expected_idx"),
        [("Foo", 0), ("Bar", 1), ("Baz", None), ('Q"t', 3), ("it's", 4), ("a]b{c}", 5)],
    )
    def it_can_get_a_style_by_id(self, style_id: str, expected_idx: int | None):
        styles = cast(
            CT_Styles,
            element(
                "w:styles/(w:style{w:styleId=Foo},w:style{w:styleId=Bar},w:style{w:styleId=Bar})"
            ),
        )
        for odd_id in ('Q"t', "it's", "a]b{c}"):
            style = element("w:style")
            style.set(qn("w:styleId"), odd_id)
            styles.append(style)

        style = styles.get_by_id(style_id)

        assert style is (None if expected_idx is None else styles[expected_idx])

    @pytest.mark.parametrize(
        ("name", "expected_idx"), [("Foo", 0), ("Bar", 1), ("Baz", None), ('Q"t', 2)]
    )
    def it_can_get_a_style_by_name(self, name: str, expected_idx: int | None):
        styles = cast(
            CT_Styles,
            element(
                "w:styles/(w:style/w:name{w:val=Foo},w:style/w:name{w:val=Bar},w:style/w:name)"
            ),
        )
        styles[2][0].set(qn("w:val"), 'Q"t')

        style = styles.get_by_name(name)

        assert style is (None if expected_idx is None else styles[expected_idx])

    @pytest.mark.parametrize(
        ("style_type", "expected_idx"),
        [
            (WD_STYLE_TYPE.PARAGRAPH, 3),
            (WD_STYLE_TYPE.CHARACTER, 1),
            (WD_STYLE_TYPE.TABLE, None),
        ],
    )
    def it_finds_the_last_default_style_of_a_type(
        self, style_type: WD_STYLE_TYPE, expected_idx: int | None
    ):
        styles = cast(
            CT_Styles,
            element(
                "w:styles/("
                "w:style{w:type=paragraph,w:default=1},"
                "w:style{w:type=character,w:default=1},"
                "w:style{w:type=paragraph},"
                "w:style{w:type=paragraph,w:default=1},"
                "w:style{w:type=table,w:default=0},"
                "w:style{w:default=1}"
                ")"
            ),
        )

        style = styles.default_for(style_type)

        assert style is (None if expected_idx is None else styles[expected_idx])

    def it_can_add_a_style_of_type(self, add_fixture):
        styles, name, style_type, builtin, expected_xml = add_fixture
        style = styles.add_style_of_type(name, style_type, builtin)
        assert styles.xml == expected_xml
        assert style is styles[-1]

    # fixtures -------------------------------------------------------

    @pytest.fixture(
        params=[
            (
                "w:styles",
                "Foo Bar",
                WD_STYLE_TYPE.LIST,
                False,
                "w:styles/w:style{w:type=numbering,w:customStyle=1,w:styleId=FooBar"
                "}/w:name{w:val=Foo Bar}",
            ),
            (
                "w:styles",
                "heading 1",
                WD_STYLE_TYPE.PARAGRAPH,
                True,
                "w:styles/w:style{w:type=paragraph,w:styleId=Heading1}/w:name{w:val=heading 1}",
            ),
        ]
    )
    def add_fixture(self, request):
        styles_cxml, name, style_type, builtin, expected_cxml = request.param
        styles = element(styles_cxml)
        expected_xml = xml(expected_cxml)
        return styles, name, style_type, builtin, expected_xml
