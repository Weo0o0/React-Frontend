import { useState } from "react";

export default function SearchBox({ /* keyword, */ onChange }) {
    const [keyword, setKeyword] = useState("");

    const handleSubmit = e => {
        e.preventDefault();
        onChange(keyword.trim());
    };

    return (
        <form onSubmit={handleSubmit}>
            <input
                type="search"
                placeholder="제목으로 검색"
                value={keyword}
                onChange={(event) => setKeyword(event.target.value)}
            />
            <button type="submit">검색</button>
        </form>
    );
}
