// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title DocumentIntegrity
 * @dev Smart contract for storing and verifying financial document SHA-256 hashes in FinGuard.
 */
contract DocumentIntegrity {
    struct DocumentRecord {
        uint256 documentId;
        string documentHash;
        uint256 timestamp;
        bool isRegistered;
    }

    // Mapping from documentId => DocumentRecord
    mapping(uint256 => DocumentRecord) private documents;

    // Mapping from documentHash => registered documentId (to avoid hash collisions)
    mapping(string => uint256) private hashToDocumentId;

    // Events
    event DocumentRegistered(
        uint256 indexed documentId,
        string documentHash,
        uint256 timestamp
    );

    /**
     * @notice Register a document's SHA-256 hash on the blockchain.
     * @param _documentId Unique database identifier of the document.
     * @param _documentHash Hexadecimal SHA-256 string generated from document bytes.
     */
    function registerDocument(uint256 _documentId, string memory _documentHash) public returns (bool) {
        require(_documentId > 0, "Invalid document ID");
        bytes memory hashBytes = bytes(_documentHash);
        require(hashBytes.length == 64, "Document hash must be 64 hexadecimal characters");
        require(!documents[_documentId].isRegistered, "Document ID is already registered on blockchain");

        documents[_documentId] = DocumentRecord({
            documentId: _documentId,
            documentHash: _documentHash,
            timestamp: block.timestamp,
            isRegistered: true
        });

        hashToDocumentId[_documentHash] = _documentId;

        emit DocumentRegistered(_documentId, _documentHash, block.timestamp);
        return true;
    }

    /**
     * @notice Retrieve registered document details from the blockchain.
     * @param _documentId Unique database identifier of the document.
     */
    function getDocument(uint256 _documentId) public view returns (
        uint256 documentId,
        string memory documentHash,
        uint256 timestamp,
        bool isRegistered
    ) {
        require(documents[_documentId].isRegistered, "Document ID not found on blockchain");
        DocumentRecord memory doc = documents[_documentId];
        return (doc.documentId, doc.documentHash, doc.timestamp, doc.isRegistered);
    }

    /**
     * @notice Verify if a given hash matches the stored blockchain hash for a document.
     * @param _documentId Unique database identifier of the document.
     * @param _documentHash Current SHA-256 hash to verify.
     */
    function verifyDocument(uint256 _documentId, string memory _documentHash) public view returns (bool) {
        if (!documents[_documentId].isRegistered) {
            return false;
        }
        return keccak256(bytes(documents[_documentId].documentHash)) == keccak256(bytes(_documentHash));
    }
}
