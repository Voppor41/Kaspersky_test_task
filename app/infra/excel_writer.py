import pandas as pd

class ExcelReportWriter:
    @staticmethod
    def create_report(data: list, output_path: str):
        df = pd.DataFrame(data)
        df.columns = [
            "Словоформа",
            "Кол-во во всем документе",
            "Кол-во в каждой строке"
        ]

        df.to_excel(output_path, index=False, engine='xlsxwriter')

        return output_path