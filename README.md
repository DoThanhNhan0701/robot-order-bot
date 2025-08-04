# 🛒 Robot Order Bot

A simple automation project built using Robocorp that automates the process of ordering robots from RobotSpareBin Industries Inc., taking screenshots, generating receipts as PDFs, and archiving the results.

## 🚀 Features

- Reads robot order data from a CSV file
- Fills out and submits the robot order form
- Handles possible submission errors with retry logic
- Takes a screenshot of the robot preview
- Generates a PDF receipt with the embedded screenshot
- Archives all receipts into a single .zip file for download

## 🧠 Tech Stack

- Robocorp
- RPA Framework
- Python 3
- Browser automation via Chromium (Playwright)
