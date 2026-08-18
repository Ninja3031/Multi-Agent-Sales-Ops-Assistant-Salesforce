/**
 * Test class for LeadQualifierService. Mocks the HTTP callout so tests
 * run without hitting the real backend (required for Apex - orgs won't
 * allow real callouts during test execution anyway).
 */
@isTest
private class LeadQualifierServiceTest {

    private class MockAgentResponse implements HttpCalloutMock {
        public HttpResponse respond(HttpRequest req) {
            HttpResponse res = new HttpResponse();
            res.setStatusCode(200);
            res.setHeader('Content-Type', 'application/json');
            res.setBody(
                '{' +
                '"score": 78,' +
                '"reasoning": ["Fits ICP", "Has budget", "Has timeline"],' +
                '"draft_email": "Hi there, following up on your interest.",' +
                '"retrieved_context": []' +
                '}'
            );
            return res;
        }
    }

    @isTest
    static void testQualifyLead_success() {
        Lead ld = new Lead(
            LastName = 'Lee',
            Company = 'Northbridge Financial',
            Description = '300 person fintech company, budget around $50k.'
        );
        insert ld;

        Test.setMock(HttpCalloutMock.class, new MockAgentResponse());

        Test.startTest();
        LeadQualifierService.QualifyResult result = LeadQualifierService.qualifyLead(ld.Id);
        Test.stopTest();

        System.assertEquals(78, result.score, 'Score should match mocked response');
        System.assertEquals(3, result.reasoning.size(), 'Should parse all reasoning bullets');
        System.assert(result.draftEmail.contains('following up'), 'Should return the drafted email');

        Lead updated = [SELECT AI_Score__c, AI_Reasoning__c, AI_Draft_Email__c FROM Lead WHERE Id = :ld.Id];
        System.assertEquals(78, updated.AI_Score__c, 'Score should be saved on the Lead');
        System.assert(updated.AI_Draft_Email__c.contains('following up'), 'Email should be saved on the Lead');
    }

    private class MockErrorResponse implements HttpCalloutMock {
        public HttpResponse respond(HttpRequest req) {
            HttpResponse res = new HttpResponse();
            res.setStatusCode(500);
            res.setBody('Internal Server Error');
            return res;
        }
    }

    @isTest
    static void testQualifyLead_backendError() {
        Lead ld = new Lead(LastName = 'Doe', Company = 'Test Co');
        insert ld;

        Test.setMock(HttpCalloutMock.class, new MockErrorResponse());

        Test.startTest();
        try {
            LeadQualifierService.qualifyLead(ld.Id);
            System.assert(false, 'Expected an exception on backend error');
        } catch (AuraHandledException e) {
            System.assert(true);
        }
        Test.stopTest();
    }
}
