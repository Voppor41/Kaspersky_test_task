import os
import re
import pandas as pd
import pymorphy3
from docx import Document
from infra.celery_app import celery_app


def get_text_lines(file_path: str):

    if file_path.endswith('.docx'):
        doc = Document(file_path)
        return [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    with open(file_path, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f.readlines() if line.strip()]


@celery_app.task(name="process_report_task")
def process_report_task(input_path: str, output_path: str):
    lines = get_text_lines(input_path)
    morph = pymorphy3.MorphAnalyzer()

    word_distribution = {}
    num_lines = len(lines)

    for idx, line in enumerate(lines):
        words = re.findall(r'\b\w+\b', line.lower())

        for word in words:
            p = morph.parse(word)[0]
            lemma = p.normal_form

            if p.tag.POS in {'PREP', 'CONJ', 'PRCL', 'INTJ'}:
                continue

            if lemma not in word_distribution:
                word_distribution[lemma] = [0] * num_lines

            word_distribution[lemma][idx] += 1

    final_data = []
    for lemma, counts in word_distribution.items():
        total_count = sum(counts)
        distribution_str = ",".join(map(str, counts))

        final_data.append({
            "Словоформа": lemma,
            "Кол-во во всём документе": total_count,
            "Кол-во в каждой из строк": distribution_str
        })

    if not final_data:
        return {"status": "Error", "message": "No words found"}

    df = pd.DataFrame(final_data).sort_values(by="Кол-во во всём документе", ascending=False)

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Анализ вхождений')
        ws = writer.sheets['Анализ вхождений']
        for col in ws.columns:
            max_len = max(len(str(cell.value)) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = max_len + 3

    return {"status": "Completed", "result_file": output_path}