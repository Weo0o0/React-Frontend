import SearchBox from "./SearchBox";

function BookToolbar({ onKeywordChange, sort, onSortChange }) {
    return(
        <div>
            <SearchBox onChange={onKeywordChange} />
            <select value={sort} onChange={e => onSortChange(e.target.value)}>
                <option value="id">등록순</option>
                <option value="price">가격 낮은 순</option>
                <option value="-price">가격 높은 순</option>
            </select>
        </div>
    );
}
export default BookToolbar;
