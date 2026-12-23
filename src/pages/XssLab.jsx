import DOMPurify from 'dompurify';

const payload = `<img src="x" onerror="console.log('읽힘:', sessionStorage.getItem('book-admin.refresh'))">`;

export default function XssLab() {
    return (
        <section>
            <h2>1. JSX 출력 (안전)</h2>
            <p>{payload}</p>
            <h2>2. dangerouslySetInnerHTML (위험)</h2>
            <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(payload) }} />
        </section>
    );
}