import os
from typing import Dict, List, Tuple

import pandas as pd


class DataLoader:
    """Load the Constitution and BNS CSV datasets into normalized documents."""

    def __init__(self, data_folder: str = "data"):
        self.data_folder = data_folder

    @staticmethod
    def _clean(value) -> str:
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return ""
        return str(value).strip()

    def load_constitution(self) -> List[Dict]:
        path = os.path.join(self.data_folder, "Constitution of India.csv")
        if not os.path.exists(path):
            path = os.path.join(self.data_folder, "Constitution Of India.csv")
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Constitution dataset not found in '{self.data_folder}'. "
                "Expected: 'Constitution of India.csv'"
            )

        df = pd.read_csv(path)
        documents: List[Dict] = []

        for _, row in df.iterrows():
            article_num = ""
            content = ""

            for col in df.columns:
                name = str(col).lower().strip()
                value = self._clean(row[col])
                if not value:
                    continue
                if name in {"article", "art", "article_no", "article number"} or (
                    "article" in name and "text" not in name
                ):
                    article_num = value
                if any(x in name for x in ("text", "description", "content", "provision")):
                    content = value

            # Positional fallback for non-standard column headers.
            if not article_num and len(df.columns) >= 1:
                article_num = self._clean(row.iloc[0])
            if not content and len(df.columns) >= 2:
                content = self._clean(row.iloc[1])

            if article_num and content:
                documents.append(
                    {
                        "type": "constitution",
                        "section_num": article_num,
                        "content": f"Article {article_num}: {content}",
                        "metadata": {
                            "document": "Constitution of India",
                            "article": article_num,
                            "type": "constitution",
                        },
                    }
                )

        return documents

    def load_bns(self) -> List[Dict]:
        path = os.path.join(self.data_folder, "bns_sections.csv")
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"BNS dataset not found in '{self.data_folder}'. "
                "Expected: 'bns_sections.csv'"
            )

        df = pd.read_csv(path)
        documents: List[Dict] = []

        for _, row in df.iterrows():
            section = self._clean(row.get("Section", ""))
            section_name = self._clean(row.get("Section_name", ""))
            description = self._clean(row.get("Description", ""))
            chapter = self._clean(row.get("Chapter", ""))
            chapter_name = self._clean(row.get("Chapter_name", ""))

            if section and description:
                content = (
                    f"BNS Section {section}: {section_name}\n\n"
                    f"{description}\n\n"
                    f"[Chapter {chapter}: {chapter_name}]"
                )
                documents.append(
                    {
                        "type": "bns",
                        "section_num": section,
                        "content": content,
                        "metadata": {
                            "document": "Bharatiya Nyaya Sanhita, 2023",
                            "section": section,
                            "section_name": section_name,
                            "chapter": chapter,
                            "chapter_name": chapter_name,
                            "type": "bns",
                        },
                    }
                )

        return documents

    def load_all(self) -> Tuple[List[str], List[dict]]:
        all_docs = self.load_constitution() + self.load_bns()
        chunks = [doc["content"] for doc in all_docs]
        metadata = [
            {
                "type": doc["type"],
                "section_num": doc.get("section_num", ""),
                "metadata": doc["metadata"],
            }
            for doc in all_docs
        ]
        return chunks, metadata

    def get_stats(self) -> dict:
        chunks, metadata = self.load_all()
        return {
            "total_chunks": len(chunks),
            "constitution": sum(m["type"] == "constitution" for m in metadata),
            "bns": sum(m["type"] == "bns" for m in metadata),
        }
