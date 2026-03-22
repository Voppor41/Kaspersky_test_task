from infra.celery_app import celery_app
from domain.analyzer import TextAnalyzer
from infra.excel_writer import ExcelReportWriter
import os


@celery_app.task(name="process_report_task")
def process_report_task(file_path: str, output_path: str):
    analyzer = TextAnalyzer()
    stats = analyzer.process_file(file_path)

    writer = ExcelReportWriter()
    writer.create_report(stats, output_path)

    if os.path.exists(file_path):
        os.remove(file_path)

    return {"status": "Completed", "result_file": output_path}