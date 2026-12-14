\name{catalogo_seriesmx}
\alias{catalogo_seriesmx}
\title{Consultar los catálogos del observatorio sin conexión}
\usage{
catalogo_seriesmx(fuente, clave = NULL, texto = NULL, frecuencia = NULL)
}
\arguments{
\item{fuente}{Institución, INEGI o Banxico.}
\item{clave}{Vector opcional de claves exactas.}
\item{texto}{Palabras que deben aparecer en la ruta, en cualquier orden.}
\item{frecuencia}{Frecuencia del catálogo, por ejemplo "mensual".}
}
\value{Un data frame con las columnas originales, ruta, enlace y metadatos.}
\description{Conserva todas las rutas de cada clave. Los metadatos describen el corte incluido en el paquete. El estado de la consulta de metadatos es distinto del estatus de una observación. Los campos ausentes se indican con NA.}
\examples{
catalogo_seriesmx("INEGI", clave = "736183")
catalogo_seriesmx("Banxico", clave = "SF17908")
}
