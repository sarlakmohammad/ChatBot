from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunks(sections: list, chunk_size=800, chunk_overlap=150) -> list:
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len
    )

    chunks = []
    for sec in sections:
        # Add extra newline separation for headers to make them stand out
        text_with_shift = "\n" + sec["text"] if sec["type"] == "header" else sec["text"]

        # if small -> direct chunking
        if len(text_with_shift) <= chunk_size:
            chunks.append({
                "text": text_with_shift,
                "metadata": {"type": sec["type"], "original_length": len(sec["text"])}
            })
        else:
            # meaningful split
            sub_chunks = text_splitter.split_text(text_with_shift)
            for sub in sub_chunks:
                chunks.append({
                    "text": sub,
                    "metadata": {"type": sec["type"], "original_length": len(sub)}
                })

    return chunks