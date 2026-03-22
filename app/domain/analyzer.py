import pymorphy3
import re
from collections import Counter

class TextAnalyzer:
    def __init__(self):
        self.morph = pymorphy3.MorphAnalyzer()
        self.word_regex = re.compile(r'[а-яёa-z]+')

    def _normalize_word(self, word: str):
        clean_word = word.lower()
        match = self.word_regex.search(clean_word)
        if not match:
            return ""

        target = match.group()
        return self.morph.parse(target)[0].normal_form

    def process_file(self, file_path: str):

        total_counts = Counter()
        line_results = []

        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                current_line_counter = Counter()
                words = line.split()

                for word in words:
                    lemma = self._normalize_word(word)
                    if lemma:
                        total_counts[lemma] += 1
                        current_line_counter[lemma] += 1

                line_results.append(dict(current_line_counter))

        return self._format_results(total_counts, line_results)

    def _format_results(self, total_counts, line_results):
        final_data = []
        num_lines = len(line_results)

        for lemma, total in total_counts.items():
            counts_per_line = []
            for line_dict in line_results:
                counts_per_line.append(str(line_dict.get(lemma, 0)))

            final_data.append({
                "wordform": lemma,
                "total": total,
                "by_lines": ",".join(counts_per_line)
            })

        return final_data