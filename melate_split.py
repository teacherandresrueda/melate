import pandas as pd
import requests
from io import StringIO

URL = "https://www.pronosticos.gob.mx/Documentos/Melate/Melate.csv"

def descargar_datos():
    r = requests.get(URL)
    r.raise_for_status()
    return pd.read_csv(StringIO(r.text))

def limpiar_y_separar(df):
    # -------- LIMPIEZA --------
    df.columns = df.columns.str.strip().str.lower()
    df = df.iloc[:, :9]

    df.columns = [
        "sorteo", "fecha",
        "n1", "n2", "n3", "n4", "n5", "n6",
        "adicional"
    ]

    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

    for col in ["sorteo","n1","n2","n3","n4","n5","n6","adicional"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna()
    df = df.sort_values(["fecha", "sorteo"]).reset_index(drop=True)

    # -------- IDENTIFICAR TIPO DE JUEGO --------
    df["tipo_id"] = df.groupby(["sorteo", "fecha"]).cumcount()

    map_tipo = {
        0: "Melate",
        1: "Revancha",
        2: "Revanchita"
    }

    df["tipo"] = df["tipo_id"].map(map_tipo)

    # Eliminar posibles filas raras
    df = df[df["tipo"].notna()]

    return df

def guardar_archivos(df):
    melate = df[df["tipo"] == "Melate"]
    revancha = df[df["tipo"] == "Revancha"]
    revanchita = df[df["tipo"] == "Revanchita"]

    melate.to_csv("melate.csv", index=False)
    revancha.to_csv("revancha.csv", index=False)
    revanchita.to_csv("revanchita.csv", index=False)

    print("✅ Archivos generados:")
    print(" - melate.csv")
    print(" - revancha.csv")
    print(" - revanchita.csv")

def main():
    print("⬇️ Descargando datos oficiales...")
    df = descargar_datos()

    print("🧹 Limpiando y estructurando...")
    df = limpiar_y_separar(df)

    print("💾 Guardando archivos separados...")
    guardar_archivos(df)

    print("\n📊 Preview:")
    print(df.head())

if __name__ == "__main__":
    main()
