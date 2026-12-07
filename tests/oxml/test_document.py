"""Unit-test suite for `docx.oxml.document` module."""

from __future__ import annotations

from typing import cast

import pytest

from docx.oxml.document import CT_Body
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P

from ..unitutil.cxml import element, xml


class DescribeCT_Body:
    """Unit-test suite for selected units of `docx.oxml.document.CT_Body`."""

    def it_knows_its_inner_content_block_item_elements(self):
        body = cast(CT_Body, element("w:body/(w:tbl, w:p,w:p)"))
        assert [type(e) for e in body.inner_content_elements] == [CT_Tbl, CT_P, CT_P]

    @pytest.mark.parametrize(
        ("body_cxml", "expected_cxml"),
        [
            ("w:body", "w:body/w:p"),
            ("w:body/w:sectPr", "w:body/(w:p,w:sectPr)"),
            ("w:body/(w:p,w:tbl,w:sectPr)", "w:body/(w:p,w:tbl,w:p,w:sectPr)"),
            ("w:body/(w:p,w:tbl)", "w:body/(w:p,w:tbl,w:p)"),
            # -- invalid: `w:sectPr` not last, so insert before the first `w:sectPr` --
            ("w:body/(w:p,w:sectPr,w:p)", "w:body/(w:p,w:p,w:sectPr,w:p)"),
            # -- invalid: more than one `w:sectPr`; a trailing one is the insertion point --
            ("w:body/(w:sectPr,w:p,w:sectPr)", "w:body/(w:sectPr,w:p,w:p,w:sectPr)"),
        ],
    )
    def it_adds_a_paragraph_before_the_sentinel_sectPr(self, body_cxml: str, expected_cxml: str):
        body = cast(CT_Body, element(body_cxml))

        p = body.add_p()

        assert body.xml == xml(expected_cxml)
        assert isinstance(p, CT_P)

    @pytest.mark.parametrize(
        ("body_cxml", "expected_cxml"),
        [
            ("w:body", "w:body/w:tbl"),
            ("w:body/(w:p,w:sectPr)", "w:body/(w:p,w:tbl,w:sectPr)"),
            ("w:body/(w:sectPr,w:p)", "w:body/(w:tbl,w:sectPr,w:p)"),
        ],
    )
    def it_inserts_a_table_before_the_sentinel_sectPr(self, body_cxml: str, expected_cxml: str):
        body = cast(CT_Body, element(body_cxml))
        tbl = cast(CT_Tbl, element("w:tbl"))

        returned = body._insert_tbl(tbl)  # pyright: ignore[reportPrivateUsage]

        assert body.xml == xml(expected_cxml)
        assert returned is tbl
