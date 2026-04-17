import { LightningElement } from 'lwc';

export default class LigtningComp extends LightningElement {
    message = 'Welcome to LWC';

    handleClick() {
        this.message = 'Button Clicked!';
    }
}
