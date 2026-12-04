# Shashank's personal projects (in addition to the resume)

## Quick facts: where Shashank works now

Shashank currently works at Swabhav Venturelabs in Mumbai as a Senior Software Engineer (since October 2023). There he is the Tech Lead for the GS Marketing engagement and also works on the BTL Agraeta platform and the RevenuAI (Nexsales) GenAI chatbot.

## Overview: list of Shashank's personal projects

Besides his work projects in the resume, Shashank has built these personal projects, all on his GitHub (github.com/shashank-1112): ScamSaathi (a WhatsApp scam checker for Indian families), Docs-to-Answers RAG API (upload PDFs and ask questions answered only from them), and InterviewPrep AI (resume-based interview questions with AI grading).

## ScamSaathi: WhatsApp scam checker for Indian families

ScamSaathi is a personal project by Shashank. It is a WhatsApp bot that checks forwarded messages, links and screenshots for scams and replies with a risk level (high, medium or low), the reasons, and what to do next, in English, Hindi or Marathi. Older parents are the main users, because they already use WhatsApp and are the easiest targets for scams. There is no app to install. GitHub: https://github.com/shashank-1112/ScamSaathi

## ScamSaathi: how the scam detection works

ScamSaathi uses a rules-first design built by Shashank. A rules engine covers 16 Indian scam types: fake electricity bills, fake KYC updates, fake police or digital arrest, OTP theft, UPI fraud, fake lottery, fake job or task scams, fake investment, fake courier, fake relative emergencies, blackmail, fake loan apps, fake reward points, fake tax refunds, fake traffic challans and screen-sharing app traps. Every link is analysed for URL shorteners, fake bank domains, risky endings, raw IP addresses and look-alike letters. Google Gemini is used only as a second opinion for unclear cases and screenshots, so most checks cost nothing. The AI can raise a risk level but never lower a high one, and it only picks from fixed reason codes, which protects the bot from prompt injection.

## ScamSaathi: family protection, privacy and tech stack

In ScamSaathi, adult children can link their parents to a family with an invite code. When a parent receives a dangerous message, the child gets an instant WhatsApp alert and sees it on a React family dashboard, so they can call before money is lost. Privacy is built in: personal data such as phone numbers, OTPs, Aadhaar, PAN and UPI IDs is masked before storage, message snippets are deleted after 30 days, and the dashboard uses passwordless one-time login links. Tech stack: Python, FastAPI, SQLAlchemy, WhatsApp Cloud API, Google Gemini API, React, TypeScript, Vite (PWA) and Docker. The backend has 46 automated tests. Shashank has tested the bot end to end on real WhatsApp with two phones; deployment to Google Cloud Run is planned next.

## Docs-to-Answers RAG API: what it does

Docs-to-Answers is a personal project by Shashank: a Retrieval-Augmented Generation (RAG) API. You upload a text-based PDF (a resume, a policy, a manual) and then ask questions about it. Google Gemini 2.5 Flash answers using only the most relevant parts of the document, the response includes the IDs of the source chunks, and when the answer is not in the document it says it does not have enough information instead of guessing. GitHub: https://github.com/shashank-1112/rag-api

## Docs-to-Answers RAG API: how it works and tech stack

In the Docs-to-Answers RAG API, the PDF text is split into 500-character overlapping chunks and stored in ChromaDB, which embeds them locally with the all-MiniLM-L6-v2 model; for each question the 3 most similar chunks are retrieved. Shashank hardened it: uploads are protected against path traversal, re-uploading a file replaces its old chunks, and the API returns a clear 503 error when Gemini is unavailable. It has a keyword-based evaluation script and 14 automated tests. Tech stack: Python, FastAPI, ChromaDB, Gemini API, pypdf, Docker Compose and Pytest.

## InterviewPrep AI: what it does

InterviewPrep AI is a personal project by Shashank. You upload your resume as a PDF and it generates 6 to 8 interview questions grounded in your actual projects and technologies, not generic ones. You answer them in the browser, and Google Gemini grades the whole interview in one call against a four-part rubric (clarity, specificity, structure and technical depth), giving a 1 to 5 rating per answer, an overall rating and 3 to 5 concrete improvement suggestions. GitHub: https://github.com/shashank-1112/interview-prep-ai

## InterviewPrep AI: how it is built and tech stack

InterviewPrep AI uses Gemini's structured-output feature (a JSON response schema) so the questions and grades always have the right shape. The backend gives clear errors for wrong or unreadable PDFs and for Gemini rate limits or outages, and it has 21 automated tests that use a fake Gemini client. Sessions are kept in memory with no database, as a deliberate MVP choice. Tech stack: Angular 21, Python, FastAPI, Google Gemini API (gemini-2.5-flash), pypdf, Docker and Pytest.
