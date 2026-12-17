type Message = {
  defaultMessage: string;
  description?: string;
};

const licenseReportStatusOptions = {
  licenseReportStatusYes: "Completed final report",
  licenseReportStatusNo: "No final report",
  licenseReportStatusIncomplete: "Incomplete final report",
};

const licenseStatusOptions = {
  licenseStatusTerminated: "Terminated",
  licenseStatusPaused: "Paused",
  licenseStatusActive: "Active",
};

const licenseRoleOptions = {
  licenseRoleCommunication: "Communication",
  licenseRoleAffiliate: "Affiliate",
  licenseRoleAssociateRinger: "Associate Ringer",
  licenseRoleRinger: "Ringer",
};

const actorTypeOptions = {
  actorTypePerson: "Person",
  actorTypeStation: "Station",
};

const actorFields = {
  actorAddress: "Address",
  actorAlternativeEmail: "Alternative e-mail",
  actorBirthDate: "Birth date",
  actorBirthYear: "Birth year",
  actorCity: "City",
  actorCOAddress: "C/O address",
  actorEmail: "E-mail",
  actorGender: "Gender",
  actorName: "Name",
  actorType: "Type",
  actorPhoneNumber1: "Phone number 1",
  actorPhoneNumber2: "Phone number 2",
  actorFullName: "Full name",
  actorFirstName: "First name",
  actorLastName: "Last name",
  actorCreationDate: "Creation date",
  actorCreationYear: "Creation year",
  actorLanguage: "Language",
  actorCountry: "Country",
  actorPostalCode: "Postal code",
  actorDescription: "Description",
};

const actorForm = {
  actorFormSave: "Save",
  actorFormAddressPlaceholder: "Enter address",
  actorFormPhoneNumberPlaceholder: "Enter phone number",
  actorFormBirthDatePlaceholder: "Enter birth date",
  actorFormBirthYearPlaceholder: "Enter birth year",
  actorFormEmailPlaceholder: "Enter e-mail",
  actorFormCityPlaceholder: "Enter city name",
  actorFormPostalCodePlaceholder: "Enter postal code",
  actorFormFullNamePlaceholder: "",
  actorFormFirstNamePlaceholder: "Enter first name",
  actorFormLastNamePlaceholder: "Enter last name",
  actorFormNamePlaceholder: "Enter name",
  actorFormLanguagePlaceholder: "Enter language",
  actorFormCountryPlaceholder: "Enter country",
  actorFormCreationDatePlaceholder: "Enter creation date",
  actorFormCreationYearPlaceholder: "Enter creation year",
  actorFormEditTitle: "Editing actor",
  actorFormAddTitle: "New actor",
  actorFormInfoSubtitle: "Basic information",
  actorFormContactSubtitle: "Contact",
  actorFormLocationSubtitle: "Location",
  actorFormDetailsSubtitle: "Details",
  actorFormDescriptionPlaceholder: "Enter description",
  actorFormSaving: "Saving actor...",
};

const licenseFields = {
  licenseStartsAt: "Start date",
  licenseEndsAt: "End date",
  licenseDescription: "Description",
  licensePermissionType: "Type",
  licensePermissionDescription: "Description",
  licensePermissionStartsAt: "Starts at",
  licensePermissionEndsAt: "Ends at",
  licensePermissionProperties: "Properties",
  licensePermissionSpecies: "Species",
  licenseActor: "Actor",
  licenseRole: "Role",
  licenseRelationId: "Associate Number",
  licenseRelationIdLocked:
    "The associate number can not be changed after a license card has been created.",
};

const licenseForm = {
  licenseFormSave: "Save",
  licenseFormTitle: "Editing license",
  licenseFormAddTitle: "New license",
  licenseFormBasicInfoSubtitle: "Basic information",
  licenseFormValiditySubtitle: "Validity period",
  licenseFormLocationSubtitle: "Location",
  licenseFormLocationPresetSubtitle: "Location presets",
  licenseFormDetailsSubtitle: "Details",
  licenseFormLicenseNumberPlaceholder: "Enter a four digit license number",
  licenseFormLicenseNumberInvalid:
    "License number must be exactly four digits.",
  licenseFormRequired: "This field is required.",
  licenseFormEndsAtBeforeStartsAt:
    "Valid to must be after or equal to valid from.",
  licenseFormFilterActors: "Search for actor",
  licenseFormFilterSpecies: "Search for species",
  licenseFormFilterProperties: "Search for property",
  licenseFormAddActor: "Add actor",
  licenseFormNoMatchingActors: "No matching actors",
  licenseFormSaveRelations: "Save relations",
  licenseFormSavePermissions: "Save permissions",
  licenseFormAddPermission: "Add permission",
};

const modals = {
  actorCreateSuccessTitle: "Actor created",
  actorCreateSuccessMessage: "The actor has been created successfully.",
  actorCreateErrorTitle: "Failed to create actor",
  actorUpdateSuccessTitle: "Actor updated",
  actorUpdateSuccessMessage: "The actor has been updated successfully.",
  actorUpdateErrorTitle: "Failed to update actor",
  licenseCreateSuccessTitle: "License created",
  licenseCreateSuccessMessage: "The license has been created successfully.",
  licenseCreateErrorTitle: "Failed to create license",
  licenseUpdateSuccessTitle: "License updated",
  licenseUpdateSuccessMessage: "The license has been updated successfully",
  licenseUpdateErrorTitle: "Failed to update license",
  ringOrderPdfErrorTitle: "An error occured",
  ringOrderPdfErrorMessage:
    "Failed to create the pdf-document of the pro-order.",
};

const pageTitles = {
  rootPageTitle: "Bird Ringing",
  welcomPageTitle: "Welcome to Bird Ringing",
  permissionsPageTitle: "Permissions",
  licensesPageTitle: "Licenses",
  licensePageTitle: "License: {license_number} {actor}",
  licenseCreationPageTitle: "Add license",
  actorsPageTitle: "Actors",
  actorPageTitle: "Actor: {name}",
  actorCreationPageTitle: "Add actor",
  ringOrderCreationPageTitle: "Create pre-order",
  ringOrdersListPageTitle: "Ring orders",
};

const messagesBase = {
  ...licenseReportStatusOptions,
  ...licenseStatusOptions,
  ...licenseRoleOptions,
  ...actorTypeOptions,
  ...actorFields,
  ...actorForm,
  ...licenseForm,
  ...licenseFields,
  ...modals,
  ...pageTitles,

  birdRinging: "Bird Ringing",
  userPermissions: "User permissions",
  userSignedOut: "You have been signed out.",
  userSignOut: "Sign out",
  userSigningOut: "Signing out",
  userWelcomeHeader: "Welcome, {name}",
  userWelcomeText: "You’re successfully logged in as an expert.",
  dashboard: "Dashboard",
  licenseListView: "Licenses",
  licenseView: "License {licenseHolder} {licenseId}",
  actorListView: "Actors",
  welcomeMessageHeader: {
    defaultMessage: "Welcome to Birdy!",
    description: "A welcome message for the start page",
  },
  welcomeMessageText: "The most fantastic place to manage your licenses.",
  goToSystem: "Go to system",
  expertsLogin: "Experts login",

  actorCreate: "Add actor",
  actorDeactivate: "Deactivate",

  actorErrorLoadingActorText:
    "Something went wrong while loading actor data for actor {actorId}.",
  actorErrorLoadingActorTitle: "Failed to load actor",
  actorFetchEmailAddresses: "Fetch e-mail addresses",
  actorFilterDescription: "Filter actor list",
  actorFilterLabel: "Filter",
  actorFilterPlaceholder: "Name, E-mail, City, License number, Role, Type",
  actorLastUpdated: "Last updated",
  actorLicenseInEffect: "In effect",
  actorLicenseExpired: "Expired",
  actorLicensePending: "Pending",
  actorLicenseValidityPeriod:
    "<from>{startsAt}</from><to><muted>to</muted> {endsAt}</to>",
  actorLicensePeriodStart: "<from>Starts at</from> {startsAt}",
  actorLicenses: "Licenses",
  actorLoadingEmailAddresses: "Loading e-mail addresses",
  actorNoEmailAddressesFound: "No e-mail addresses were found",
  actorNoAddress: "no address",
  actorNoCity: "no city",
  actorNoCurrentLicenses: "No current licenses",
  actorNoEmailAddress: "no e-mail address",
  actorNoPhoneNumber: "no phone number",
  actorPreviousLicenses: "Previous licenses",
  actorRoles: "Roles",
  actorSendLicenses: "Send licenses",
  actorUpdatedAt: "Updated at {date}",

  licenseActors: "Ringers / associate ringers",
  licenseCommunication: "Communication",
  licenseCommunicationNote: "Note",
  licenseCreate: "Add license",
  licenseCreateLicenseDocuments: "Create license documents",
  licenseCreateLicenseDocumentsConfirmText:
    "Do you want to create license cards for all ringers and associate ringers for selected licenses?",
  licenseCreatedAt: "Created at {date}",
  licenseCreatingLicenseDocuments: "Creating license documents",
  licenseDeactivate: "Deactivate",
  licenseDeliveryStatusSent: "Sent",
  licenseDeliveryStatusReceived: "Received",
  licenseDeliveryStatusBounced: "Bounced",
  licenseDeliveryStatusFailed: "Failed",
  documentReference: "Reference",
  documentAdd: "Add document",
  documentCancel: "Cancel",
  documentConfirm: "Confirm document upload",
  documentRefreshError:
    "The document was uploaded, but the license could not be refreshed.",
  documentSelected: "Selected file",
  documentUpload: "Upload",
  documentUploading: "Uploading...",
  documentUploadSuccess: "Document uploaded.",
  documents: "Documents",
  licenseDownloadLicenses: "Download licenses (ZIP)",
  licenseDownloadLicensesText: "Downloading license cards",
  licenseErrorLoadingLicenseText:
    "Something went wrong while loading license with {licenseId}",
  licenseErrorLoadingLicenseTitle: "Failed to load license",
  licenseFetchEmailAddresses: "Fetch license holder e-mail addresses",
  licenseFilterDescription: "Filter license list",
  licenseFilterLabel: "Filter",
  licenseFilterPlaceholder:
    "License number, Type, License holder, Trapping methods, Last email sent at",
  licenseHistory: "History",
  licenseHolder: "License holder",
  licenseId: "License number",
  licenseLastEmailSentAt: "Last e-mail sent at",
  licenseCardTableHeader: "Card",
  licensePermitTableHeader: "Permit",
  licenseCardCreated: "License card created",
  licensePermitCreated: "Permit created",
  licenseLicenseDownloadLoading: "Preparing licenses package for download...",
  licenseLicenseDownloadSucceeded: "Downloading licenses package",
  licenseLocation: "Location",
  licenseNoCommunication: "No communication",
  licenseNoConnectedActors: "No connected actors",
  licenseNoDocuments: "No documents",
  licenseNoPermissions: "No permissions",
  licenseNoPreviousVerions: "No previous versions",
  licenseNumberOfAssociateRingers: "Number of associate ringers",
  licensePermissionPeriodClosed: "<from></from>{startsAt}<to> to </to>{endsAt}",
  licensePermissionPeriodOpenBackward: "<to>until </to>{endsAt}",
  licensePermissionPeriodOpenForward: "<from>from </from>{startsAt}",
  licensePermissions: "Permissions",
  licenseReportStatus: "Final report status",
  licenseSelectedLicenses: "Selected licenses",
  licenseNoLicensesSelected:
    "Please choose at least one license from the list to complete this action",
  licenseSendLicenses: "Send licenses",
  licenseSendLicensesConfirmText:
    "Do you want to send license cards to all ringers and associate ringers of the selected licenses?",
  licenseSendLicensesFailed: "Failed to send licenses. Please try again later.",
  licenseSendLicensesSucceeded: "{sent} e-mails sent successfully.",
  licenseSendingLicenses: "Sending licenses...",
  licenseSpecies: "Species",
  licenseSendLicensesSelectedActorsConfirmText:
    "Do you want to send license cards to the selected ringers/associate ringers?",
  licenseSelectedActors: "Selected ringers/associate ringers",
  licenseNoActorsSelected: "No ringer/associate ringer selected.",
  licenseNotifyRinger: "Notify ringer",
  licenseNotifyRingerHelp:
    "Also send a bundled e-mail to the license ringer with the selected associate ringers' documents.",
  licenseSelectAllActors: "Select all",
  licenseRingerBundleMessagesSent: "Ringer bundle e-mails sent: {count}",
  licenseRingerBundleMessageSent: "Ringer bundle e-mail sent.",
  licenseRingerBundleError: "Ringer bundle error: {error}",
  licenseRingerBundleFailedMessages: "Ringer bundle failed messages",
  licenseSkippedMessages: "Skipped messages",
  licenseSkippedMessageRow: "{licenseNumber} {actor} ({reason})",
  licenseFailedMessagesDetails: "Failed messages",
  licenseFailedMessageRow: "{to}: {details}",
  licenseSkippedMessagesCountByReason: "Skipped messages ({reason}): {count}",
  licenseStatus: "License status",
  licenseTrappingMethods: "Trapping methods",
  licenseType: "Type",
  licenseUpdatedAt: "Updated at {date}",
  licenseStatusSummary:
    "<param>Year: </param>{year}, <param>status: </param>{status}",
  licenseSendDisabledInactive: "License must be active to send communication.",
  licenseInactiveLicensesSkipped: "Inactive licenses skipped",
  buttonCreateDocuments: "Create documents",

  permitCreateDocuments: "Create permits",
  permitCreateDocumentsConfirmText:
    "Do you want to create permits for all ringers and associate ringers for selected licenses?",
  permitCreatingDocuments: "Creating permit documents",
  permitDownloadLoading: "Preparing permits package for download...",
  permitDownloadSucceeded: "Downloading permits package",
  permitDownloadZip: "Download permits (ZIP)",
  permitDownloadZipText: "Downloading permits",

  paginationFirst: "First",
  paginationLast: "Last",
  paginationNext: "Next",
  paginationPrevious: "Previous",

  abortModal: "Abort",
  backModal: "Back",
  batchActions: "Batch actions",
  closeModal: "Close",
  continueModal: "Continue",
  featureNotImplemented: "This feature is not yet implemented",
  loadingData: "Loading data",
  okModal: "Ok",
  selectOption: "Select an option",
  selectMultipleOptions: "Select multiple options",
  selectAll: "Select all",
  selectNone: "Select none",
  selectionSizeComparison: "{selectedCount} selected of {fullCount}",
  unknownError: "An unknown error occurred.",
  edit: "Edit",
  done: "Done",
  standardBatchResponse: `<h>Files created:</h>
    <box>{filenames}</box>
    {has_inactive_licenses, select,
      true {<h>Inactive licenses:</h><box>{inactive_licenses}</box>}
      other {}
    }`,
  createdAt: "Created at {date}",
  total: "Total",
  yes: "yes",
  no: "no",

  permissionTypesHeading: "Permission types",
  permissionGlobalPropertiesHeading: "Global properties",
  permissionTypeAddTitle: "Add permission type",
  permissionTypeEditTitle: "Edit permission type",
  permissionPropertyAddButton: "Add property",
  permissionPropertyAddGlobalButton: "Add global property",
  permissionPropertyAddGlobalTitle: "Add global permission property",
  permissionPropertyEditTitle: "Edit property",
  permissionPropertyAddToTypeTitle: 'Add property to "{label}"',
  permissionTypeAddedMessage: "Permission type added.",
  permissionTypeUpdatedMessage: "Permission type updated.",
  permissionPropertyAddedMessage: "Property added.",
  permissionPropertyUpdatedMessage: "Property updated.",
  permissionFormNameLabel: "Name",
  permissionFormNamePlaceholder: "Add a name",
  permissionFormDescriptionLabel: "Description",
  permissionFormDescriptionPlaceholder: "Add a description",
  permissionFormSave: "Save",
  permissionFormAdd: "Add",
  permissionTypesEmpty: "No permission types yet.",
  permissionPropertiesGlobalEmpty: "No global properties yet.",
  permissionTypeNoPropertiesYet: "{label} has no properties yet.",
  permissionLoading: "Loading permissions…",
  permissionLoadError: "Could not load permissions.",
  permissionsHeading: "Permissions",
  permissionPropertyEditAriaLabel: 'Edit property "{label}"',
  permissionTypeEditAriaLabel: 'Edit permission type "{label}"',
  ringOrderListHeading: "Ring orders",
  ringOrderListOrderId: "Ring order",
  ringOrderListEmpty: "No orders yet.",
  ringOrderListLoadError: "Could not load orders.",
  ringOrderListStatus: "Status",
  ringSequenceStatusPreOrder: "Pre-order",
  ringSequenceStatusOrdered: "Ordered",
  ringSequenceStatusInStock: "In stock",
  ringOrderCreateView: "Create pre-order",
  ringOrderFormAddTitle: "Create pre-order",
  ringOrderFormIntro:
    "Add ring sequences to the pre-order. Each sequence is a range of rings in a series, with a ring type and an amount.",
  ringOrderFilterDescription:
    "Filter ring orders by series, ring type, or other criteria.",
  ringOrderFilterLabel: "Filter",
  ringOrderFilterPlaceholder: "Series, Ring order ID, Ring type",
  ringOrderLoadError: "Could not load ring series and ring types.",
  ringOrderCartSequence: "Sequence",
  ringOrderCartActions: "Actions",
  ringOrderCartRemove: "Remove {sequence}",
  ringOrderCartEmpty: "No sequences added",
  ringOrderFormSubmit: "Create pre-order",
  ringOrderCreateSuccessTitle: "Pre-order created",
  ringOrderCreateSuccessMessage:
    "Pre-order {id} has been created with these sequences:",
  ringOrderCreateErrorTitle: "Failed to create pre-order",
  ringOrderPdfTitle: "Pre-Order Overview",
  ringOrderPdfSequencesTitle: "Sequences",
  ringOrderPdfSpecificationsTitle: "Ring type specifications",
  ringOrderPdfDownload: "Create pdf",
  ringSequenceFormSeries: "Series",
  ringSequenceFormSpecification: "Ring type",
  ringSequenceFormSpecificationHelp:
    "Type code {typeCode}, {variant}, {material}. Diameter {diameter}, thickness {thickness}, height {height}, weight {weight}.",
  ringSequenceFormStartNumber: "Start number",
  ringSequenceFormQuantity: "Amount",
  ringSequenceFormLastNumber: "Last ring number: {number}",
  ringSequenceFormSelect: "Please select",
  ringSequenceFormNewSeries: "Add new series",
  ringSequenceFormAdd: "Add to pre-order",
  ringSequenceFormRequired: "This field is required.",
  ringSequenceFormMinValue: "Enter a whole number of at least 1.",
  ringSequenceFormEndNumberTooLarge:
    "The end number {endNumber} does not fit in {digits} digits.",
  ringSequenceFormOverlap:
    "The sequence {sequence} overlaps with {other} in this pre-order.",
  ringSpecificationDefinitionsShow: "Show ring type definitions",
  ringSpecificationDefinitionsHide: "Hide ring type definitions",
  ringSpecificationSelect: "Select {name}",
  ringSpecificationName: "Name",
  ringSpecificationTypeCode: "Type code",
  ringSpecificationVariant: "Variant",
  ringSpecificationMaterial: "Material",
  ringSpecificationDiameter: "Diameter",
  ringSpecificationThickness: "Thickness",
  ringSpecificationHeight: "Height",
  ringSpecificationWeight: "Weight",
  ringSeriesFormTitle: "Create new series",
  ringSeriesFormPrefix: "Prefix",
  ringSeriesFormHasWebAddress: "Web address",
  ringSeriesFormShowLegacyFormat: "Show legacy format",
  ringSeriesFormColor: "Color",
  ringSeriesFormNoColor: "No color",
  ringSeriesFormAdd: "Create series",
  ringSeriesFormCancel: "Cancel",
  ringSeriesFormPrefixHelp:
    "Letters and digits only, without blanks or periods, and ending with a letter. Leave it empty for ring numbers with digits only.",
  ringSeriesFormPrefixCharacters:
    "The prefix can only contain letters and digits.",
  ringSeriesFormPrefixEndsWithDigit:
    "The prefix must end with a letter. Digits at the end of the ring number belong to the number of digits. Leave the prefix empty for ring numbers with digits only.",
  ringSeriesFormNumberOfDigits: "Number of digits",
  ringSeriesFormNumberOfDigitsInvalid: "Enter a whole number of at least 1.",
  ringSeriesFormRingNumberTooLong:
    "The prefix and the digits can be at most {length} characters together.",
  ringSeriesFormPrefixDiscouraged:
    "The prefix should not contain letters that easily can be confused with others: {characters}",
  ringSeriesFormPrefixNotEuring:
    "Letters outside A–Z are not valid in EURING ring numbers: {characters}",
  ringSeriesFormPreview:
    "Ring number format: {ringNumber} ({digits, plural, one {# digit} other {# digits}})",
};

function makeMessageMap<T extends { [P in keyof T]: Message | string }>(
  messages: T,
): { [P in keyof T]: { id: P } & Message } {
  const messageMap = Object.keys(messages).reduce<
    Partial<{ [P in keyof T]: { id: P } & Message }>
  >((acc, key) => {
    const recordKey = key as keyof T;
    const messageOrString = messages[recordKey];
    const message: Message =
      typeof messageOrString === "string"
        ? {
            defaultMessage: messageOrString,
          }
        : messageOrString;
    acc[recordKey] = {
      id: recordKey,
      ...message,
    };
    return acc;
  }, {});
  return messageMap as { [P in keyof T]: { id: P } & Message };
}

function makeTranslationMap<T extends { [P in keyof T]: Message | string }>(
  messages: T,
): { [P in keyof T]: string } {
  const messageMap = Object.keys(messages).reduce<
    Partial<{ [P in keyof T]: string }>
  >((acc, key) => {
    const recordKey = key as keyof T;
    const messageOrString = messages[recordKey];
    acc[recordKey] =
      typeof messageOrString === "string"
        ? messageOrString
        : messageOrString.defaultMessage;
    return acc;
  }, {});
  return messageMap as { [P in keyof T]: string };
}

export const messages = makeMessageMap(messagesBase);
export const defaultMessages = makeTranslationMap(messages);
export type TranslationMap = typeof defaultMessages;
