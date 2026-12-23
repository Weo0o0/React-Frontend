import { useEffect, useState } from "react";
import BookToolbar from "./BookToolbar";
import { loadSampleBooks } from "./sampleBooks";
import AddBookForm from "./AddBookForm";
import BookTable from "./BookTable";

const SORTERS = {
    id: (a, b) => a.id - b.id,
    price: (a, b) => a.price - b.price,
    '-price': (a, b) => b.price - a.price,
};

export default function StaticBookPage() {
    const [books, setBooks] = useState([]);
    const [keyword, setKeyword] = useState("");
    const [sort, setSort] = useState("id");
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        let ignore = false;
        loadSampleBooks().then((books) => {
            if (!ignore) {
                setBooks(books);
                setLoading(false);
            }
        });
        return () => {
            ignore = true;
        };
    }, []);

    useEffect(() => {
        document.title = `도서 관리 (${books.length}권)`
    }, [books]);

    const visible = books
        .filter(book => book.title?.includes(keyword.trim()))
        .sort(SORTERS[sort]);

    const handleAdd = book => {
        const nextId = Math.max(0, ...books.map(b => b.id)) + 1;
        setBooks(prev => [...prev, { ...book, id: nextId, isbn: null }]);
    };

    const handleDelete = bookId => setBooks(prev => prev.filter(b => b.id !== bookId));

    return (
        <main>
            <h1>도서 관리</h1>
            <AddBookForm onAdd={handleAdd} />
            <BookToolbar onKeywordChange={setKeyword} sort={sort} onSortChange={setSort} />
            {loading && <p>데이터를 불러오는 중입니다.</p>}
            {!loading && (
                visible.length === 0 ?
                    <p>조건에 맞는 도서가 없습니다.</p> : <BookTable books={visible} onDelete={handleDelete} caption="샘플 도서 목록" />
            )}
            <p>전체 {books.length}권 중 {visible.length}권 표시</p>
        </main>
    );
}
