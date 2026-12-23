import { useState } from 'react';
import { Link, useSearchParams } from 'react-router';
import { listBooks } from '../api/books';
import { listAuthors } from '../api/authors';
import ErrorMessage from '../components/ErrorMessage';
import Pagination from '../components/Pagination';
// import { useAsync } from '../hooks/useAsync';
import { keepPreviousData, useQuery } from '@tanstack/react-query';

const PAGE_SIZE = 10;
const SORT_OPTIONS = [
    { value: 'id', label: '등록순' },
    { value: 'price', label: '가격 낮은 순' },
    { value: '-price', label: '가격 높은 순' },
];

export default function BookListPage() {
    const [searchParams, setSearchParams] = useSearchParams();
    const sort = searchParams.get('sort') ?? 'id';
    const skip = Number(searchParams.get('skip') ?? 0);
    const authorId = searchParams.get('author_id') ?? '';

    const q = searchParams.get('q') ?? '';
    const [keyword, setKeyword] = useState(q);

    function updateParams(changes) {
        const next = new URLSearchParams(searchParams);
        for (const [key, value] of Object.entries(changes)) {
            if (value === '' || value === null || value === undefined) next.delete(key);
            else next.set(key, String(value));
        }
        setSearchParams(next);
    }

    function handleSearch(event) {
        event.preventDefault();
        updateParams({ q: keyword.trim(), skip: '' });
    }

    // const { data: authors = [] } = useAsync((signal) => listAuthors({}, signal), []);
    const { data: authors = [] } = useQuery({
        queryKey: ["authors"], 
        queryFn: ({signal}) => listAuthors({}, signal),
    });

    // const {
    //     data: page,
    //     error,
    //     loading,
    // } = useAsync((signal) => listBooks({ q, authorId, sort, skip, limit: PAGE_SIZE }, signal), [q, authorId, sort, skip]);
    const { data: page, error, isPending: loading } = useQuery({
        queryKey: ["books", "list", { q, authorId, sort, skip }], 
        queryFn: ({signal}) => listBooks({ q, authorId, sort, skip, limit: PAGE_SIZE }, signal), 
        placeholderData: keepPreviousData,
    });

    return (
        <section>
            <h1>도서 목록</h1>
            <form className="toolbar" onSubmit={handleSearch}>
                <input
                    type="search"
                    placeholder="제목으로 검색"
                    maxLength={50}
                    value={keyword}
                    onChange={(e) => setKeyword(e.target.value)}
                />
                <button type="submit">검색</button>
                <select value={authorId} onChange={(e) => updateParams({ author_id: e.target.value, skip: '' })}>
                    <option value="">모든 저자</option>
                    {authors.map((a) => (
                        <option key={a.id} value={a.id}>
                            {a.name}
                        </option>
                    ))}
                </select>
                <select value={sort} onChange={(e) => updateParams({ sort: e.target.value, skip: '' })}>
                    {SORT_OPTIONS.map((option) => (
                        <option key={option.value} value={option.value}>
                            {option.label}
                        </option>
                    ))}
                </select>
            </form>

            <ErrorMessage error={error} />
            {loading && <p className="muted">불러오는 중입니다.</p>}

            {page && !loading && page.items.length === 0 && <p>조건에 맞는 도서가 없습니다.</p>}
            {page && page.items.length > 0 && (
                <table className="table">
                    <thead>
                        <tr>
                            <th>번호</th>
                            <th>제목</th>
                            <th>저자</th>
                            <th className="num">가격</th>
                        </tr>
                    </thead>
                    <tbody>
                        {page.items.map((book) => (
                            <tr key={book.id}>
                                <td>{book.id}</td>
                                <td>
                                    <Link to={`/books/${book.id}`}>{book.title}</Link>
                                </td>
                                <td>{book.author?.name}({book.owner_id})</td>
                                <td className="num">{book.price.toLocaleString('ko-KR')}원</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
            {page && (
                <Pagination
                    total={page.total}
                    skip={page.skip}
                    limit={page.limit}
                    onChange={(nextSkip) => updateParams({ skip: nextSkip })}
                />
            )}
        </section>
    );
}
