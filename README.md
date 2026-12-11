# SWYNEX-Define-interfaces
# SWYNEX – Define Interfaces

## Virtual Sensor Interface Validator

**Task 01 – Define Interfaces**  
**SWYNEX Technologies – Embedded Systems Internship (Curriculum V2)**

## 1. Project Overview

This project focuses on defining and implementing a standard interface for a virtual sensor monitoring system.

The system accepts simulated sensor readings in CSV or JSON format, validates the input data according to predefined rules, and separates valid and invalid records into different output files.

The main objective is to ensure data consistency, accuracy, and reliability in embedded system applications.

## 2. Problem Statement

Sensor data may contain missing values, incorrect formats, duplicate IDs, invalid sensor types, and out-of-range readings.

Without proper validation, incorrect data can affect system reliability.

This project provides a structured interface and validation mechanism to identify errors and process sensor readings safely.

## 3. Objectives

- Define a standard virtual sensor data interface.
- Support CSV and JSON input formats.
- Validate sensor readings using predefined rules.
- Identify missing and invalid values.
- Detect duplicate sample IDs.
- Generate separate validated and rejected output files.
- Maintain data accuracy without silently modifying incorrect records.

## 4. Sensor Parameters

The system supports three virtual sensor types:

| Sensor | Unit | Valid Range |
|---|---|---|
| Voltage | Volt (V) | 0–100 |
| Current | Ampere (A) | 0–100 |
| Temperature | Celsius (°C) | -40–125 |

These units and ranges are documented engineering assumptions for the practice dataset.

## 5. Interface Design

Each sensor reading contains six fields:

1. `sample_id`
2. `timestamp`
3. `sensor`
4. `value`
5. `threshold`
6. `status`

The system checks every field before accepting a record.

## 6. System Workflow

1. Receive sensor readings through CSV or JSON.
2. Read the input file.
3. Check required fields and data formats.
4. Validate sensor types and numerical ranges.
5. Detect duplicate sample IDs.
6. Separate valid and invalid records.
7. Generate output CSV files.
8. Display the processing summary.

## 7. Technologies Used

- Programming Language: Python
- Data Formats: CSV and JSON
- Libraries: Python Standard Library
- Version Control: Git and GitHub

## 8. Project Files

- `sensor_interface.py` – Main sensor validation program.
- `interface-spec.md` – Virtual sensor interface specification.
- `data-dictionary.csv` – Sensor data field information.
- `practice-data.csv` – Sample sensor readings.
- `mock-input.json` – JSON input example.
- `run_tests.py` – Validation test runner.
- `validation-template.csv` – Validation template.
- `validation-results.csv` – Validation results.
- `t01` to `t08` files – Test input and output examples.
- `README.md` – Project documentation.

## 9. Output Files

The system generates two main output files:

**validated-readings.csv**

Contains accepted sensor records with two additional fields:

- `unit` – Sensor measurement unit.
- `over_threshold` – Indicates whether the sensor value exceeds its threshold.

**rejected-readings.csv**

Contains rejected records with:

- Row number
- Sample ID
- Error code
- Error description

## 10. Error Handling

The system identifies errors such as:

- Missing values
- Invalid sample IDs
- Duplicate sample IDs
- Incorrect timestamps
- Unknown sensor types
- Invalid status values
- Invalid numerical values
- Values outside permitted ranges
- Missing columns
- Empty or unreadable files

Invalid records are rejected instead of being automatically corrected.

## 11. How to Run the Project

### Prerequisites

- Python 3.8 or above
- Git (optional)

### Step 1: Clone the Repository

```bash
git clone https://github.com/selvapragadeesh8762-svg/SWYNEX-Define-interfaces.git
```

### Step 2: Open the Project Folder

```bash
cd SWYNEX-Define-interfaces
```

### Step 3: Run the Validator

For CSV input:

```bash
python sensor_interface.py practice-data.csv
```

For JSON input:

```bash
python sensor_interface.py mock-input.json
```

### Step 4: Run the Tests

```bash
python run_tests.py
```

## 12. Limitations

- Uses simulated sensor data rather than physical hardware.
- Sensor units and ranges are assumed for the practice dataset.
- Does not include hardware drivers or communication protocols.
- Does not implement real-time monitoring or alarm control.
- Duplicate detection is performed within an individual input file.

## 13. Future Enhancements

- Integrate real sensors with microcontrollers.
- Add real-time sensor monitoring.
- Develop a graphical monitoring dashboard.
- Introduce alert and notification mechanisms.
- Support IoT-based sensor communication.

## 14. Conclusion

The Virtual Sensor Interface Validator provides a structured approach to defining and validating sensor data.

It demonstrates the importance of standard interfaces, input validation, error handling, and reliable data processing in embedded systems.

This project builds a foundation for future sensor-based and IoT applications.

---

**Project:** SWYNEX – Define Interfaces  
**Task:** 01  
**Domain:** Embedded Systems  
**Data:** Synthetic / Fictional Practice Data
