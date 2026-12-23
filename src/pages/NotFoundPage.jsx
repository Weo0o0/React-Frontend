import { Link } from 'react-router';

export default function NotFoundPage() {
    return (
        <section>
            <h1>페이지를 찾을 수 없습니다</h1>
            <p className="muted">요청하신 페이지가 존재하지 않거나 이동되었을 수 있습니다.</p>
            <Link to="/">도서 목록으로 돌아가기</Link>
        </section>
    );
}
