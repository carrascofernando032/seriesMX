#' Consultar los catálogos del observatorio sin conexión
#'
#' Conserva todas las rutas de cada clave. Los metadatos describen el corte
#' incluido en el paquete. El estado de la consulta de metadatos es distinto
#' del estatus de una observación. Los campos ausentes se indican con NA.
#' @param fuente Institución, INEGI o Banxico.
#' @param clave Vector opcional de claves exactas.
#' @param texto Palabras que deben aparecer en la ruta, en cualquier orden.
#' @param frecuencia Frecuencia del catálogo, por ejemplo "mensual".
#' @return Un data frame con las columnas originales, ruta, enlace y metadatos.
#' @export
#' @examples
#' catalogo_seriesmx("INEGI", clave = "736183")
#' catalogo_seriesmx("Banxico", clave = "SF17908")
catalogo_seriesmx <- function(fuente, clave = NULL, texto = NULL, frecuencia = NULL) {
  fuente <- match.arg(fuente, c("INEGI", "Banxico"))
  bie <- fuente == "INEGI"
  x <- if (bie) seriesMX::catalogo_maestro_inegi else seriesMX::catalogo_maestro_banxico
  campo <- if (bie) "clave_bie" else "clave_sie"
  if (!is.null(clave)) {
    x <- x[x[[campo]] %in% toupper(trimws(as.character(clave))), , drop = FALSE]
  }
  if (!is.null(frecuencia)) {
    x <- x[tolower(x$frecuencia) %in% tolower(frecuencia), , drop = FALSE]
  }
  cols <- if (bie) c("segmento", paste0("nivel_", 1:10)) else c("sectores", "ruta_sie")
  ruta <- character(nrow(x))
  for (col in cols) {
    v <- trimws(as.character(x[[col]]))
    ok <- !is.na(v) & nzchar(v)
    ruta[ok] <- ifelse(nzchar(ruta[ok]), paste(ruta[ok], v[ok], sep = " \u203a "), v[ok])
  }
  x$ruta <- ruta
  if (!is.null(texto)) {
    stopifnot(is.character(texto), length(texto) == 1L, !is.na(texto))
    normal <- function(z) chartr("áéíóúü", "aeiouu", tolower(enc2utf8(z)))
    palabras <- strsplit(normal(trimws(texto)), "[[:space:]]+")[[1L]]
    dic <- normal(ruta)
    keep <- rep(TRUE, nrow(x))
    for (p in palabras) {
      if (startsWith(p, "desestacionalizad")) p <- "desestacionalizad"
      if (p == "pib") p <- "producto interno bruto"
      keep <- keep & grepl(p, dic, fixed = TRUE)
    }
    x <- x[keep, , drop = FALSE]
  }
  archivo <- system.file("catalogos", paste0(tolower(fuente), ".tsv.xz"),
                         package = "seriesMX", mustWork = TRUE)
  con <- xzfile(archivo, "rt", encoding = "UTF-8")
  on.exit(close(con))
  m <- utils::read.delim(con, quote = "", colClasses = "character",
                         na.strings = "", comment.char = "", fill = FALSE)
  pos <- match(x[[campo]], m$clave)
  if (anyNA(pos) || anyDuplicated(m$clave)) stop("Revise las claves del corte.")
  x$enlace <- if (nrow(x)) {
    paste0("https://buscador.seriesmx.com.mx/?serie=", x[[campo]], "&fuente=", fuente)
  } else character()
  for (col in names(m)[-1L]) x[[col]] <- m[[col]][pos]
  x
}
