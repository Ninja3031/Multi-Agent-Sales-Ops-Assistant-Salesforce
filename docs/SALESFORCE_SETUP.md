# Salesforce Setup Guide

These are quick clicks in Setup — not code — so they're documented here
rather than as metadata XML.

## 1. Create 3 custom fields on Lead

Setup -> Object Manager -> Lead -> Fields & Relationships -> New

| Field Label     | API Name            | Type          | Notes                  |
|------------------|---------------------|---------------|-------------------------|
| AI Score         | `AI_Score__c`        | Number (3,0)  | 0-100                   |
| AI Reasoning      | `AI_Reasoning__c`     | Long Text Area (1000) | stores bullet points |
| AI Draft Email    | `AI_Draft_Email__c`   | Long Text Area (2000) | editable draft         |

## 2. Create the Named Credential

Setup -> Named Credentials -> New Named Credential

- Label: `Lead Qualifier API`
- Name: `Lead_Qualifier_API`  (must match the string in `LeadQualifierService.cls`)
- URL: your deployed backend URL, e.g. `https://your-app.onrender.com`
- Identity Type: Anonymous (no auth needed for this demo backend)
- Generate Authorization Header: unchecked (Anonymous doesn't need it)

Once created, Apex's `callout:Lead_Qualifier_API/qualify-lead` will resolve
to `https://your-app.onrender.com/qualify-lead` automatically.

> If your Salesforce org still blocks the callout, also add the same
> base URL under Setup -> Remote Site Settings as a fallback.

## 3. Deploy the Apex classes and LWC

Using Salesforce CLI (sf):

```bash
sf project deploy start --source-dir salesforce/classes
sf project deploy start --source-dir salesforce/lwc
```

Or: zip the `salesforce/` folder contents and use Setup -> Deploy ->
Deploy Metadata (Metadata API) if you don't have the CLI installed.

## 4. Add the component to the Lead page

1. Open any Lead record
2. Click the gear icon -> Edit Page (Lightning App Builder)
3. Drag the **AI Lead Qualifier** component from the Custom list onto the page
4. Save -> Activate -> set as org default (or just for you, for the demo)

## 5. Test it

1. Open a Lead with a `Description` filled in (this is what gets sent as "notes")
2. Click **Qualify Lead** in the new component
3. You should see the score, reasoning, and a drafted email within a few seconds
