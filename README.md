# Performance Improvement Plan Generator

Internal Streamlit tool for support engineering managers to generate structured,
fair, measurable, and consistent Performance Improvement Plans (PIPs).

## Features

- Captures the performance situation, primary concern area, role level, and PIP duration.
- Embeds the seven support engineering focus areas in the AI prompt.
- Applies PIP design principles for measurable goals, sustained performance, communication tracking, workload support, and weekly review from week one.
- Calls Anthropic Claude Sonnet 4.6 through the Messages API.
- Displays the generated PIP in a clean dark-themed card.
- Saves generated PIPs to an in-session library using Streamlit session state.

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Set your Anthropic API key:

   ```bash
   export ANTHROPIC_API_KEY="your-api-key"
   ```

3. Run the app:

   ```bash
   streamlit run app.py
   ```

## Required environment variable

- `ANTHROPIC_API_KEY`: API key used to call the Anthropic Messages API.

## App inputs

- **Describe the performance situation**: Role, specific gaps, duration, coaching already attempted, and examples.
- **Primary Concern Area**: One of the seven support engineering focus areas.
- **Role Level**: Associate, Mid-level, Senior, or Lead.
- **PIP Duration (weeks)**: Defaults to 8 weeks.

## Generated PIP sections

The app asks Claude to return these sections:

1. Overview
2. Diagnosis
3. Improvement Goals & KPIs
4. Manager Support Commitment
5. Weekly Review Structure
6. Success Criteria
7. Sign-off