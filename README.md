# AutoPE - Automated Prompt Engineering System

AutoPE ist ein webbasiertes System zur automatisierten Prompt-Erstellung und -Optimierung. Die Anwendung ermöglicht es Benutzern, durch einen iterativen Prozess hochwertige Prompts für verschiedene Anwendungen zu entwickeln.

## Features

- **Webbasierte Benutzeroberfläche**: Intuitive Gradio-Oberfläche für einfache Bedienung
- **Streaming-Unterstützung**: Echtzeit-Antworten während der Generierung
- **Iterativer Prozess**: Vierstufiger Problemlösungsprozess für optimale Prompt-Erstellung
- **Unterstützung für verschiedene Prompt-Techniken**: Zero-Shot, Few-Shot, Chain-of-Thought, Self-Consistency und mehr
- **Flexible Modellwahl**: Dropdown-Menü zur Auswahl verschiedener Large Language Models
- **System-Prompt-Management**: Integrierter System-Prompts für unterschiedliche Anwendungsfälle (erweiterbar)

## Technologie-Stack

- **Python 3.10+**: Hauptprogrammiersprache
- **Gradio**: Webframework für die Benutzeroberfläche
- **AsyncIO**: Asynchrone Verarbeitung für Streaming-Funktionen
- **Pydantic**: Datenvalidierung und -serialisierung
- **OpenAI API**: Schnittstelle zu Large Language Models
- **Ollama**: Lokale Modellunterstützung

## Installation

### Voraussetzungen

- Python 3.10 oder höher
- Ollama (für lokale Modellunterstützung)
- Optional: OpenAI API Key für Cloud-Modelle

### Einrichtung

1. Klonen Sie das Repository:
```bash
git clone https://github.com/FBR65/autope.git
cd autope
```

2. Erstellen Sie eine virtuelle Umgebung:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows
```

3. Installieren Sie die Abhängigkeiten:
```bash
uv sync
```

4. Starten Sie Ollama (falls lokale Modelle verwendet werden sollen):
```bash
ollama serve
```

## Verwendung

1. Starten Sie die Anwendung:
```bash
uv run python app.py
```

2. Öffnen Sie Ihren Webbrowser und navigieren Sie zu `http://localhost:7860`

3. Wählen Sie ein Modell aus der Dropdown-Liste

4. Geben Sie Ihr Thema oder Ihre Anfrage in das Textfeld ein

5. Klicken Sie auf "Senden", um den Prompt-Erstellungsprozess zu starten

## Der Prompt-Erstellungsprozess

AutoPE folgt einem strukturierten vierstufigen Prozess:

1. **Problemanalyse**: Identifizierung und Definition des Problems
2. **Zielsetzung**: Klare Definition der gewünschten Ergebnisse
3. **Lösungsgenerierung**: Anwendung verschiedener Prompt-Techniken
4. **Bewertung und Auswahl**: Aus der besten Lösung basierend auf Kriterien

## Unterstützte Prompt-Techniken

- Zero-Shot Prompting
- Few-Shot Prompting
- Chain-of-Thought Prompting
- Self-Consistency Prompting
- Retrieval-Augmented Generation
- Role-Playing Prompting
- Instruction Prompting
- Persona Prompting
- Constraint Prompting
- Separation of Concerns
- Tree-of-Thoughts
- Step-Back Prompting
- Least-to-Most Prompting
- R.A.C.E. Prompting
- S.T.A.R. Prompting
- P.A.S.T.O.R. Prompting

## Lizenz

Dieses Projekt ist unter der AGPLv3-Lizenz lizenziert. Siehe die Datei [LICENSE](LICENSE) für weitere Details.


## Lizenzhinweis

Dieses Programm ist freie Software: Sie können es unter den Bedingungen der GNU Affero General Public License, wie von der Free Software Foundation, Version 3 der Lizenz oder (nach Ihrer Wahl) jeder neueren Version veröffentlichten, weiterverbreiten und/oder modifizieren.

Dieses Programm wird in der Hoffnung, dass es nützlich sein wird, aber OHNE JEDE GEWÄHRLEISTUNG, bereitgestellt; sogar ohne die implizite Gewährleistung der MARKTFÄHIGKEIT oder EIGNUNG FÜR EINEN BESTIMMTEN ZWECK. Siehe die GNU Affero General Public License für weitere Details.

Eine Kopie der GNU Affero General Public License finden Sie in der Datei LICENSE im Hauptverzeichnis dieses Projekts.