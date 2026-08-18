/**
 * LeadQualifierService
 *
 * Calls the external AI agent backend to qualify a Lead, then saves the
 * score, reasoning, and drafted email back onto the Lead record.
 *
 * Uses a Named Credential ("Lead_Qualifier_API") instead of a hardcoded
 * endpoint so the callout URL and any auth are managed centrally in
 * Setup, not in code - this is what lets you swap environments
 * (local -> staging -> prod backend) without touching Apex.
 */
public with sharing class LeadQualifierService {

    private static final String NAMED_CREDENTIAL = 'callout:Lead_Qualifier_API';

    public class QualifyResult {
        @AuraEnabled public Integer score;
        @AuraEnabled public List<String> reasoning;
        @AuraEnabled public String draftEmail;
    }

    /**
     * Called from the Lightning Web Component. Takes a Lead Id, sends its
     * details to the AI backend, saves the result on the Lead, and returns
     * it to the UI in one round trip.
     */
    @AuraEnabled
    public static QualifyResult qualifyLead(Id leadId) {
        Lead ld = [
            SELECT Id, Name, Company, Description
            FROM Lead
            WHERE Id = :leadId
            LIMIT 1
        ];

        Map<String, Object> payload = new Map<String, Object>{
            'name' => ld.Name,
            'company' => ld.Company,
            'notes' => ld.Description == null ? '' : ld.Description
        };

        HttpRequest req = new HttpRequest();
        req.setEndpoint(NAMED_CREDENTIAL + '/qualify-lead');
        req.setMethod('POST');
        req.setHeader('Content-Type', 'application/json');
        req.setBody(JSON.serialize(payload));
        req.setTimeout(20000);

        Http http = new Http();
        HttpResponse res = http.send(req);

        if (res.getStatusCode() != 200) {
            throw new AuraHandledException(
                'AI service error (' + res.getStatusCode() + '): ' + res.getBody()
            );
        }

        Map<String, Object> body = (Map<String, Object>) JSON.deserializeUntyped(res.getBody());

        QualifyResult result = new QualifyResult();
        result.score = (Integer) body.get('score');
        result.draftEmail = (String) body.get('draft_email');

        result.reasoning = new List<String>();
        for (Object item : (List<Object>) body.get('reasoning')) {
            result.reasoning.add((String) item);
        }

        // Save back onto the Lead so the qualification persists.
        ld.AI_Score__c = result.score;
        ld.AI_Reasoning__c = String.join(result.reasoning, '\n');
        ld.AI_Draft_Email__c = result.draftEmail;
        update ld;

        return result;
    }
}
