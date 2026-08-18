import { LightningElement, api } from 'lwc';
import { ShowToastEvent } from 'lightning/platformShowToastEvent';
import qualifyLead from '@salesforce/apex/LeadQualifierService.qualifyLead';

const LOADING_MESSAGES = [
    'Researching product fit...',
    'Scoring the lead...',
    'Drafting the email...'
];

export default class LeadQualifier extends LightningElement {
    @api recordId; // automatically populated on a Lead record page

    isLoading = false;
    errorMessage = '';
    result = null;
    loadingMessage = LOADING_MESSAGES[0];

    _loadingInterval;

    handleQualify() {
        this.isLoading = true;
        this.errorMessage = '';
        this.result = null;
        this._cycleLoadingMessages();

        qualifyLead({ leadId: this.recordId })
            .then((data) => {
                this.result = {
                    score: data.score,
                    reasoning: data.reasoning,
                    draftEmail: data.draftEmail
                };
            })
            .catch((error) => {
                this.errorMessage = this._extractErrorMessage(error);
            })
            .finally(() => {
                this.isLoading = false;
                clearInterval(this._loadingInterval);
            });
    }

    handleEmailEdit(event) {
        this.result = { ...this.result, draftEmail: event.target.value };
    }

    handleCopyEmail() {
        navigator.clipboard.writeText(this.result.draftEmail).then(() => {
            this.dispatchEvent(
                new ShowToastEvent({
                    title: 'Copied',
                    message: 'Email draft copied to clipboard.',
                    variant: 'success'
                })
            );
        });
    }

    _cycleLoadingMessages() {
        let i = 0;
        this.loadingMessage = LOADING_MESSAGES[0];
        this._loadingInterval = setInterval(() => {
            i = (i + 1) % LOADING_MESSAGES.length;
            this.loadingMessage = LOADING_MESSAGES[i];
        }, 1200);
    }

    _extractErrorMessage(error) {
        if (error && error.body && error.body.message) {
            return error.body.message;
        }
        return 'Something went wrong qualifying this lead. Please try again.';
    }
}
